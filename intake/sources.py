"""Read the text of an incoming order message (.eml or plain text)."""
from email import policy
from email.parser import BytesParser
from pathlib import Path


def read_message(path: str | Path) -> str:
    path = Path(path)
    if path.suffix.lower() == ".eml":
        message = BytesParser(policy=policy.default).parse(path.open("rb"))
        body = message.get_body(preferencelist=("plain",))
        text = body.get_content() if body else ""
        return f"From: {message['from']}\nSubject: {message['subject']}\n\n{text}"
    return path.read_text(encoding="utf-8")
