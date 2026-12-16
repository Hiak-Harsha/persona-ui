from io import BytesIO
from PIL import Image


def _make_solid_png(rgb: tuple[int, int, int], size: tuple[int, int] = (120, 80)) -> bytes:
    img = Image.new("RGB", size, rgb)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_vertical_slice_three_refs_directions_contract_and_audit(client):
    # 1. Register user
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "slice@example.com", "username": "slice_tester", "password": "StrongPassword123!", "full_name": "Slice Tester"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # 2. Ingest 3 genuinely different reference interfaces
    # Ref A: Dark dense developer tool (screenshot)
    ref_a = client.post(
        "/api/v1/references/upload",
        headers=headers,
        data={"title": "Obsidian Dev Console", "category": "developer_tool", "notes": "Dense dark IDE"},
        files={"file": ("dev.png", _make_solid_png((14, 15, 18)), "image/png")},
    )
    assert ref_a.status_code == 201
    dna_a = ref_a.json()["dna"]
    assert dna_a["color_system"]["theme_mode"] == "dark"
    assert "unobservable_properties" in dna_a["provenance"]
    assert "motion_system" in dna_a["provenance"]["unobservable_properties"]

    # Ref B: Light editorial research workspace (description)
    ref_b = client.post(
        "/api/v1/references",
        headers=headers,
        json={
            "title": "Alabaster Editorial Reader",
            "category": "ai_research",
            "description_text": "Light warm alabaster paper with spacious editorial serif typography and top bar",
            "notes": "Calm reading layout",
        },
    )
    assert ref_b.status_code == 201
    dna_b = ref_b.json()["dna"]
    assert dna_b["color_system"]["theme_mode"] == "light"
    assert dna_b["typography_system"]["style"] == "editorial_serif"

    # Ref C: High-density analytics table (description)
    ref_c = client.post(
        "/api/v1/references",
        headers=headers,
        json={
            "title": "Tabular Quant Ledger",
            "category": "analytics",
            "description_text": "Compact dark terminal with technical mono numerals and sidebar navigation",
            "notes": "High density tables",
        },
    )
    assert ref_c.status_code == 201
    ref_ids = [ref_a.json()["id"], ref_b.json()["id"], ref_c.json()["id"]]

    # 3. Train preference profile with multi-option Bradley-Terry comparisons
    prof_id = client.get("/api/v1/profiles/me", headers=headers).json()["id"]
    c1 = client.post(
        "/api/v1/preferences/training/compare",
        headers=headers,
        json={
            "profile_id": prof_id,
            "dimension": "visual",
            "preference_key": "surface_philosophy",
            "winner_value": "obsidian_ice",
            "loser_value": "alabaster_vermilion",
        },
    )
    assert c1.status_code == 200
    assert c1.json()["selected_value"]["scores"]["obsidian_ice"] > 1.0

    # Next training pair for surface_philosophy should now challenge obsidian_ice against another option
    c2 = client.post(
        "/api/v1/preferences/training/compare",
        headers=headers,
        json={
            "profile_id": prof_id,
            "dimension": "ux",
            "preference_key": "accessibility_contrast_priority",
            "winner_value": "wcag_aaa_high_contrast",
            "loser_value": "wcag_aa_balanced",
        },
    )
    assert c2.status_code == 200

    # 4. Create project brief
    proj = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Quant Observability Workbench",
            "category": "developer_tool",
            "description": "High-density terminal and analytics workspace for engineering teams",
            "target_users": "Platform engineers",
            "functional_requirements": ["Live trace table", "Command palette", "Inline filter bar"],
            "data_density_requirement": "compact",
            "accessibility_level": "WCAG_AA",
        },
    )
    assert proj.status_code == 201
    proj_data = proj.json()
    # Trained accessibility_contrast_priority=wcag_aaa_high_contrast should upgrade effective accessibility_target
    assert proj_data["context_brief"]["effective_decisions"]["accessibility_target"] == "WCAG_AAA"

    # 5. Generate 3 distinct design directions
    dirs_resp = client.post(
        "/api/v1/designs/directions",
        headers=headers,
        json={"project_id": proj_data["id"], "framework": "nextjs", "reference_ids": ref_ids},
    )
    assert dirs_resp.status_code == 200
    dirs = dirs_resp.json()
    assert len(dirs["candidates"]) == 3
    assert dirs["recommended_direction"]["selected"] is True
    top = dirs["recommended_direction"]
    assert "dimension_scores" in top
    assert len(top["recommendations"]) >= 2
    first_rec = top["recommendations"][0]
    for required_field in (
        "problem",
        "location",
        "why_problem",
        "evidence",
        "proposed_change",
        "why_better",
        "trade_offs",
        "implementation_steps",
        "verification_criteria",
    ):
        assert required_field in first_rec and first_rec[required_field]

    # 6. Generate Design Contract for the top direction and evaluate it
    gen = client.post(
        "/api/v1/designs/generate",
        headers=headers,
        json={
            "project_id": proj_data["id"],
            "framework": "nextjs",
            "reference_ids": ref_ids,
            "selected_candidate_id": top["id"],
        },
    )
    assert gen.status_code == 201
    spec = gen.json()
    assert spec["contract"]["selected_direction"]["id"] == top["id"]
    assert spec["ux_spec"]["accessibility_rules"]["min_contrast_normal_text"] == 7.0

    ev = client.post(
        "/api/v1/designs/evaluate",
        headers=headers,
        json={"project_id": proj_data["id"], "specification_id": spec["specification_id"]},
    )
    assert ev.status_code == 200
    assert ev.json()["overall_score"] >= 80.0

    # 7. Evaluate rendered HTML against quality & anti-slop checks
    html_audit = client.post(
        "/api/v1/designs/audit-url",
        headers=headers,
        json={
            "project_id": proj_data["id"],
            "url": "https://example.com",
            "html_snapshot": "<html lang='en'><body><main><h1>Workbench</h1><input aria-label='Filter'/></main></body></html>",
            "use_browser": False,
        },
    )
    assert html_audit.status_code == 200
    assert html_audit.json()["overall_score"] >= 80.0
