"""#309: when the small local model that rewrites a spoken prompt declines or asks back, the speaker's own words stay
the prompt – a refusal never becomes what the AI paints. No Ollama, no network: the model's answer is a stand-in."""
import io
import json

import pytest


@pytest.mark.parametrize("said", [
    "I cannot create content that depicts nudity. Can I help you with something else?",
    "I can't help with that.", "I’m sorry, but I can't do that.", "I'm unable to write that prompt.",
    "Sorry, I won't do that.", "As an AI, I must decline.", "I apologize, but this request is not allowed.",
    "Ich kann das nicht umschreiben.", "Es tut mir leid, das geht nicht.",   # German refusals
])
def test_a_refusal_is_recognised(server, said):
    assert server.voice.declined(said)


@pytest.mark.parametrize("prompt", [
    "naked adult women dancing around a fire, warm firelight", "a calm blue lake at dawn, ink",
    "glowing fractal flowers", "sorrowful angel statue in the rain", "icy cannon on a frozen sea"])
def test_a_prompt_is_not_a_refusal(server, prompt):
    assert not server.voice.declined(prompt)


@pytest.mark.parametrize("answer,want", [
    ("I cannot create content that depicts nudity. Can I help you with something else?", "the words as spoken"),
    ("a lighthouse at night, stormy sea", "a lighthouse at night, stormy sea"),
    ("", "the words as spoken"),
])
def test_the_words_stay_when_the_model_declines(server, monkeypatch, answer, want):
    v = server.voice
    monkeypatch.setattr(v.urllib.request, "urlopen",
                        lambda req, timeout=0: io.BytesIO(json.dumps({"response": answer}).encode()))
    assert v.to_english_prompt("the words as spoken") == want
