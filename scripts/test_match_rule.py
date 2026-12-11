from match_rule import classify


def test_rules():
    own = "criteo.com"
    assert classify("criteo.com", "criteo", own) is None
    assert classify("criteo.shop", "criteo", own) == "tld_swap"
    assert classify("critteo.com", "criteo", own) == "typo_homoglyph"
    assert classify("cirteo.com", "criteo", own) == "typo_homoglyph"
    assert classify("cr1teo.net", "criteo", own) == "typo_homoglyph"
    assert classify("xn--crteo-o2e.com", "criteo", own) == "typo_homoglyph"
    assert classify("criteo-login.com", "criteo", own) == "combo"
    assert classify("criteo1.com", "criteo", own) == "typo_homoglyph"
    assert classify("mycriteo-ads.com", "criteo", own) == "combo"
    assert classify("mycriteoads.com", "criteo", own) is None
    assert classify("example.com", "criteo", own) is None
    assert classify("teamvlewer.com", "teamviewer", "teamviewer.com") == "typo_homoglyph"
    assert classify("bet-online.com", "t-online", "t-online.de") is None
    assert classify("6t-online.com", "t-online", "t-online.de") == "typo_homoglyph"
    assert classify("t-online-login.com", "t-online", "t-online.de") == "combo"
    assert classify("rnixpanel.com", "mixpanel", "mixpanel.com") == "typo_homoglyph"


if __name__ == "__main__":
    test_rules()
    print("ok")
