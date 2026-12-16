import io
from PIL import Image


def _register_and_auth(client, email: str, username: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": username, "password": "StrongPassword123!", "full_name": username},
    )
    assert res.status_code == 201, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _make_png_bytes(color=(15, 20, 30)) -> bytes:
    img = Image.new("RGB", (120, 80), color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_end_to_end_workflow_and_isolation(client):
    # 1. Register User A and verify default profile & curated starter references
    headers_a = _register_and_auth(client, "alice@example.com", "alice_ui")
    prof_res = client.get("/api/v1/profiles/me", headers=headers_a)
    assert prof_res.status_code == 200
    profile_a_id = prof_res.json()["id"]

    starters_res = client.get("/api/v1/references", headers=headers_a)
    assert starters_res.status_code == 200
    assert len(starters_res.json()) >= 10

    # 2. Upload screenshot reference & extract Design DNA (markers for unobservable motion)
    png_bytes = _make_png_bytes((12, 16, 24))
    upload_res = client.post(
        "/api/v1/references/upload",
        headers=headers_a,
        data={"title": "Dark Dev Console", "category": "developer_tool"},
        files={"file": ("console.png", png_bytes, "image/png")},
    )
    assert upload_res.status_code == 201, upload_res.text
    ref1 = upload_res.json()
    assert ref1["processing_status"] == "completed"
    assert ref1["dna"]["color_system"]["theme_mode"] == "dark"
    assert ref1["dna"]["motion_system"]["intensity"] == "unknown"

    # 3. Create description reference (light editorial) & correct Design DNA
    ref2_res = client.post(
        "/api/v1/references",
        headers=headers_a,
        json={
            "title": "Editorial Research Paper",
            "category": "ai_research",
            "description_text": "Light spacious editorial serif layout with minimal top bar navigation.",
        },
    )
    assert ref2_res.status_code == 201
    ref2 = ref2_res.json()

    dna_patch = client.patch(
        f"/api/v1/references/{ref2['id']}/dna",
        headers=headers_a,
        json={"typography_system": {"scale_ratio": 1.35}, "correction_note": "Set editorial scale"},
    )
    assert dna_patch.status_code == 200
    assert dna_patch.json()["typography_system"]["scale_ratio"] == 1.35

    # 4. Pairwise preference training (Bradley-Terry update)
    next_q = client.get("/api/v1/preferences/training/next", headers=headers_a)
    assert next_q.status_code == 200
    q_data = next_q.json()

    cmp_res = client.post(
        "/api/v1/preferences/training/compare",
        headers=headers_a,
        json={
            "profile_id": profile_a_id,
            "dimension": q_data["dimension"],
            "preference_key": q_data["preference_key"],
            "winner_value": q_data["option_a"]["value"],
            "loser_value": q_data["option_b"]["value"],
        },
    )
    assert cmp_res.status_code == 200
    assert cmp_res.json()["observation_count"] == 1
    assert cmp_res.json()["bt_score"] > 1.0

    # 5. Create project & verify Project Override does NOT mutate Global Profile
    proj_res = client.post(
        "/api/v1/projects",
        headers=headers_a,
        json={
            "name": "Portfolio Site",
            "category": "portfolio",
            "description": "Personal visual showcase",
            "data_density_requirement": "spacious",
        },
    )
    assert proj_res.status_code == 201
    proj_id = proj_res.json()["id"]

    override_res = client.put(
        f"/api/v1/projects/{proj_id}/overrides",
        headers=headers_a,
        json={"project_overrides": {"theme_mode": "light"}, "component_overrides": {"card": {"radius": "12px"}}},
    )
    assert override_res.status_code == 200
    assert override_res.json()["global_profile_modified"] is False

    # 6. Generate Personal Design Contract & retrieve via REST API
    gen_res = client.post(
        "/api/v1/designs/generate",
        headers=headers_a,
        json={"project_id": proj_id, "framework": "nextjs", "reference_ids": [ref1["id"]]},
    )
    assert gen_res.status_code == 201, gen_res.text
    assert "tokens" in gen_res.json()
    assert "--pui-bg:" in gen_res.json()["css_variables"]
    assert "vue" in gen_res.json()["framework_artifacts"]
    assert "svelte" in gen_res.json()["framework_artifacts"]
    assert "figma_variables" in gen_res.json()["framework_artifacts"]

    tokens_res = client.get(f"/api/v1/projects/{proj_id}/tokens", headers=headers_a)
    assert tokens_res.status_code == 200

    # 7. Remix incompatible references & detect conflict warning
    remix_res = client.post(
        "/api/v1/designs/remix",
        headers=headers_a,
        json={
            "project_id": proj_id,
            "reference_ids": [ref1["id"], ref2["id"]],
            "property_map": {"layout": ref1["id"], "typography": ref2["id"]},
            "instruction": "Make it compact",
        },
    )
    assert remix_res.status_code == 201
    conflicts = remix_res.json()["conflicts_detected"]
    assert any(c["code"] == "DENSITY_TYPOGRAPHY_MISMATCH" for c in conflicts)

    # 8. Evaluate generated design contract
    eval_res = client.post("/api/v1/designs/evaluate", headers=headers_a, json={"project_id": proj_id})
    assert eval_res.status_code == 200
    assert eval_res.json()["overall_score"] > 0
    assert len(eval_res.json()["evidence"]) >= 4

    # 9. External AI Agent authentication via X-API-Key
    key_res = client.post("/api/v1/auth/api-keys", headers=headers_a, json={"name": "MCP Agent"})
    assert key_res.status_code == 201
    raw_key = key_res.json()["raw_key"]

    agent_design = client.get(f"/api/v1/projects/{proj_id}/design", headers={"X-API-Key": raw_key})
    assert agent_design.status_code == 200
    assert agent_design.json()["contract"]["project"]["name"] == "Portfolio Site"

    # 10. Multi-user isolation: User B cannot access User A's project or profile
    headers_b = _register_and_auth(client, "bob@example.com", "bob_ui")
    forbidden_proj = client.get(f"/api/v1/projects/{proj_id}", headers=headers_b)
    assert forbidden_proj.status_code == 404
    forbidden_prof = client.get(f"/api/v1/profiles/{profile_a_id}", headers=headers_b)
    assert forbidden_prof.status_code == 404

    # 11. SSRF Protection: internal/localhost URLs are rejected
    ssrf_res = client.post(
        "/api/v1/references/url",
        headers=headers_a,
        json={"title": "Internal Probe", "source_url": "http://127.0.0.1:8000/api/v1/system/health"},
    )
    assert ssrf_res.status_code == 400

    # 12. Deleting a profile handles dependent preferences cleanly
    clone_res = client.post(
        f"/api/v1/profiles/{profile_a_id}/clone?new_slug=temp-clone&new_name=Temp%20Clone",
        headers=headers_a,
    )
    assert clone_res.status_code == 201
    clone_id = clone_res.json()["id"]
    del_res = client.delete(f"/api/v1/profiles/{clone_id}", headers=headers_a)
    assert del_res.status_code == 200


def test_feedback_promotion_components_and_quality_checks(client):
    headers = _register_and_auth(client, "carol@example.com", "carol_ux")

    # 1. Repeated feedback across 2 submissions triggers promotion suggestion
    fb1 = client.post(
        "/api/v1/preferences/feedback",
        headers=headers,
        json={"preference_key": "editing_pattern", "new_value": "inline_editing", "reason": "Faster workflow"},
    )
    assert fb1.status_code == 200
    assert fb1.json()["suggest_global_promotion"] is False

    fb2 = client.post(
        "/api/v1/preferences/feedback",
        headers=headers,
        json={"preference_key": "editing_pattern", "new_value": "inline_editing", "reason": "Prefer inline again"},
    )
    assert fb2.status_code == 200
    assert fb2.json()["suggest_global_promotion"] is True

    # 2. Component registry creation & retrieval
    comp_res = client.post(
        "/api/v1/components",
        headers=headers,
        json={"name": "CommandBar", "component_type": "command_palette", "framework": "react"},
    )
    assert comp_res.status_code == 201
    assert "export function Commandbar" in comp_res.json()["code_artifact"]

    # 3. Quality engine detects low WCAG contrast and excessive border-radius anti-pattern
    eval_bad = client.post(
        "/api/v1/designs/evaluate",
        headers=headers,
        json={
            "contract_override": {
                "tokens": {
                    "colors": {"bg": "#111111", "text_primary": "#222222"},
                    "typography": {"scale_ratio": 1.2},
                    "spacing": {"unit_px": 4},
                    "radius": {"md": "24px"},
                },
                "ux_specification": {"state_requirements": {"empty_state": "x", "loading_state": "y", "error_state": "z"}},
            }
        },
    )
    assert eval_bad.status_code == 200
    data = eval_bad.json()
    assert any(p["pattern"] == "excessive_rounded_corners" for p in data["anti_patterns_detected"])
    assert any(not e["passed"] for e in data["evidence"] if e["check"] == "wcag_text_contrast")

    # 4. Agent integration bundle endpoint returns portable MCP config & SKILL.md
    bundle_res = client.get("/api/v1/integrations/agent-bundle", headers=headers)
    assert bundle_res.status_code == 200
    bundle = bundle_res.json()
    assert "persona-ui" in bundle["mcp_server_entry"]
    assert "setup-agent" in bundle["cli_setup_command"]
    assert "PERSONA UI" in bundle["skill_markdown"]

    # 5. Portable .persona.json import
    imp_res = client.post(
        "/api/v1/profiles/import",
        headers=headers,
        json={
            "name": "Imported Studio",
            "slug": "imported-studio",
            "scope_level": "category",
            "project_category": "developer_tool",
            "preferences": [
                {"dimension": "ux", "preference_key": "keyboard_first_navigation", "selected_value": "keyboard_first"}
            ],
        },
    )
    assert imp_res.status_code == 201
    assert imp_res.json()["slug"] == "imported-studio"

    # 6. HTML snapshot WCAG & anti-slop audit
    audit_res = client.post(
        "/api/v1/designs/audit-url",
        headers=headers,
        json={
            "url": "http://localhost:3000",
            "html_snapshot": "<html><body><div class='rounded-3xl rounded-3xl rounded-3xl rounded-3xl rounded-3xl rounded-3xl bg-gradient- bg-gradient- bg-gradient- bg-gradient-'><input type='text'></div></body></html>",
        },
    )
    assert audit_res.status_code == 200
    audit = audit_res.json()
    assert any(p["pattern"] == "excessive_gradients" for p in audit["anti_patterns_detected"])
    assert any(not e["passed"] for e in audit["evidence"] if e["check"] == "semantic_main_landmark")


def test_calculated_project_recommendations(client):
    headers = _register_and_auth(client, "dave@example.com", "dave_arch")

    # Project 1: High-frequency developer telemetry & CLI tool
    p1 = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "KubeLog CLI Console",
            "category": "developer_tool",
            "description": "Real-time Kubernetes logs, telemetry metrics, and keyboard shortcuts for power users.",
        },
    )
    assert p1.status_code == 201
    recs1 = {r["preference_key"]: r for r in p1.json()["context_brief"]["recommended_preferences"]}
    assert recs1["information_density"]["recommended_value"] == "compact"
    assert recs1["keyboard_first_navigation"]["recommended_value"] == "keyboard_first"
    assert recs1["information_density"]["calculated_score"] > 0.75

    # Project 2: Healthcare patient intake portal requiring WCAG AAA
    p2 = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Patient Care Intake",
            "category": "saas",
            "description": "Public healthcare patient portal with medical compliance, intake forms, and WCAG accessibility.",
        },
    )
    assert p2.status_code == 201
    recs2 = {r["preference_key"]: r for r in p2.json()["context_brief"]["recommended_preferences"]}
    assert recs2["accessibility_contrast_priority"]["recommended_value"] == "wcag_aaa_high_contrast"
    assert recs2["feedback_and_undo"]["recommended_value"] == "explicit_confirm_modal"


def test_semantic_search_and_guest_sandbox(client):
    # 1. Guest sandbox creates an isolated workspace with starter references
    guest_res = client.post("/api/v1/auth/demo-guest")
    assert guest_res.status_code == 201
    token = guest_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Semantic search ranks editorial/light references for "calm light serif"
    sem_res = client.get("/api/v1/references?q=calm%20light%20serif&semantic=true", headers=headers)
    assert sem_res.status_code == 200
    titles = [r["title"] for r in sem_res.json()]
    assert len(titles) >= 1
    assert any("Editorial" in t for t in titles[:2])


def test_color_hunt_palette_remix_and_wcag_guarantee(client):
    headers = _register_and_auth(client, "eva@example.com", "eva_palette")

    # 1. Recommend palettes for an ai_research project
    rec_res = client.post(
        "/api/v1/palettes/recommend",
        headers=headers,
        json={"project_category": "ai_research", "description": "Calm editorial research workspace"},
    )
    assert rec_res.status_code == 200
    recs = rec_res.json()["recommendations"]
    assert len(recs) >= 3
    assert all(r["wcag_text_contrast"] >= 4.5 for r in recs)

    # 2. Remix a low-contrast pastel Color Hunt palette; PERSONA UI must enforce readable ink >= 7.0:1
    remix_res = client.post(
        "/api/v1/palettes/remix",
        headers=headers,
        json={"raw_colors": ["#FFB5A7", "#FCD5CE", "#F8EDEB", "#F9DCC4"], "target_polarity": "light", "project_category": "portfolio"},
    )
    assert remix_res.status_code == 200
    remixed = remix_res.json()
    assert remixed["wcag_text_contrast"] >= 7.0
    assert remixed["wcag_status"] == "AAA"

