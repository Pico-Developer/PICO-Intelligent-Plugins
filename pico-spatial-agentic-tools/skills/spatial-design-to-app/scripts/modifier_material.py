"""Locate material calls in bounded Kotlin modifier chains, preserving annotations."""
import re


def masked_source(raw):
    # Preserve offsets and lines; quoted comment-like text is not an annotation.
    pattern = r'"""[\s\S]*?"""|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|/\*[\s\S]*?\*/|//[^\n]*'
    comments = []

    def blank(match):
        if match[0].startswith(("//", "/*")):
            comments.append((match.start(), match.end(), match[0]))
        return re.sub(r"[^\n]", " ", match[0])

    return re.sub(pattern, blank, raw), comments


def material_chains(raw):
    code, comments = masked_source(raw)
    chains = []
    for root in re.finditer(r"\b[A-Za-z_]\w*\b", code):
        pos = root.end()
        calls = []
        while True:
            method = re.match(r"\s*\.\s*([A-Za-z_]\w*)\s*(?=[({])", code[pos:])
            if not method:
                break
            call_start = pos + method.start() + method[0].index(".")
            cursor = pos + method.end()
            pairs = {"(": ")", "[": "]", "{": "}"}
            complete = True
            # A Kotlin modifier may take parentheses, a lambda, or both.
            for opener in ("(", "{"):
                if cursor >= len(code) or code[cursor] != opener:
                    continue
                stack = [pairs[opener]]
                cursor += 1
                while cursor < len(code) and stack:
                    char = code[cursor]
                    if char in pairs:
                        stack.append(pairs[char])
                    elif char in ")]}":
                        if char != stack.pop():
                            complete = False
                            break
                    cursor += 1
                if stack or not complete:
                    complete = False
                    break
                # Only consume whitespace when a trailing lambda follows.
                after = cursor
                while after < len(code) and code[after].isspace():
                    after += 1
                if after < len(code) and code[after] == "{":
                    cursor = after
            if not complete:
                break
            calls.append((method[1], call_start, cursor))
            pos = cursor
        if not calls:
            continue
        annotation_start = root.start()
        # Include standalone leading comments, but never cross other code.
        for start, end, _ in reversed(comments):
            if end <= annotation_start and not raw[end:annotation_start].strip():
                annotation_start = start
        annotation = "\n".join(text for start, end, text in comments
                               if annotation_start <= start and end <= pos
                               and not any(a < start < b for _, a, b in calls))
        for index, (name, start, end) in enumerate(calls):
            if name == "backgroundMaterial":
                chains.append((start, end, any(c[0] == "clip" for c in calls[:index]), annotation))
    return code, {start: (end, clipped, annotation) for start, end, clipped, annotation in chains}
