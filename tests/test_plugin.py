from famulus_linkedin import LinkedInPlugin


def test_contract():
    p = LinkedInPlugin()
    assert [t["function"]["name"] for t in p.tools] == ["linkedin_post"]
    assert p.is_gated("linkedin_post", {})
    assert "hello world" in p.describe("linkedin_post", {"text": "hello world"})


def test_unauthorized_is_clear_error(tmp_path, monkeypatch):
    from famulus import config
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    try:
        LinkedInPlugin().execute("linkedin_post", {"text": "x"})
        raise AssertionError("should have raised")
    except RuntimeError as e:
        assert "famulus-linkedin-auth" in str(e)
