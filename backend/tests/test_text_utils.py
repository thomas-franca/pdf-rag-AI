from app.services.text_utils import clean_extracted_text, looks_like_noisy_text


def test_clean_extracted_text_removes_noisy_lines() -> None:
    text = "A clean introductory line.\nq_v...k| ~ @@@|k %%Uv\nAnother clean line."
    cleaned = clean_extracted_text(text)

    assert "A clean introductory line." in cleaned
    assert "Another clean line." in cleaned
    assert "q_v" not in cleaned


def test_looks_like_noisy_text_detects_garbled_content() -> None:
    assert looks_like_noisy_text("q_v...k| ~ @@@|k %%Uv")
    assert looks_like_noisy_text("Academic Writing Module wgvb...Ul cix\\_x@@i D...lk**i Dci wfw## K++i")
    assert not looks_like_noisy_text("This paragraph explains the main topic clearly.")
