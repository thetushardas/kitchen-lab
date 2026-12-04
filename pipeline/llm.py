"""Provider-agnostic LLM client (stdlib only)."""
import json, os, re, time, urllib.request, urllib.error


class LLMError(Exception):
    pass


def _post(url, headers, body, timeout=240, retries=4):
    data = json.dumps(body).encode()
    delay = 6
    for i in range(retries):
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:500]
            if e.code in (429, 500, 502, 503, 529) and i < retries - 1:
                ra = e.headers.get("Retry-After", "")
                time.sleep(min(int(ra) if ra.isdigit() else delay, 90))
                delay *= 2
                continue
            raise LLMError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError) as e:
            if i < retries - 1:
                time.sleep(delay)
                delay *= 2
                continue
            raise LLMError(str(e))
    raise LLMError("retries exhausted")


def complete(conf, system, prompt, max_tokens=4000, temperature=0.6):
    provider = os.environ.get("NP_PROVIDER") or conf["provider"]
    model = os.environ.get("NP_MODEL") or conf["models"].get(provider, "")

    if provider == "mock":
        from tests.mock_llm import respond
        return respond(system, prompt)

    if provider == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise LLMError("ANTHROPIC_API_KEY is not set")
        d = _post("https://api.anthropic.com/v1/messages",
                  {"content-type": "application/json", "x-api-key": key,
                   "anthropic-version": "2023-06-01"},
                  {"model": model, "max_tokens": max_tokens, "temperature": temperature,
                   "system": system, "messages": [{"role": "user", "content": prompt}]})
        return "".join(b.get("text", "") for b in d.get("content", []))

    if provider in ("github_models", "openai"):
        if provider == "github_models":
            url = "https://models.github.ai/inference/chat/completions"
            key = os.environ.get("MODELS_TOKEN") or os.environ.get("GITHUB_TOKEN")
        else:
            url = conf["openai_base_url"].rstrip("/") + "/chat/completions"
            key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise LLMError(f"No API token available for provider '{provider}'")
        d = _post(url, {"Content-Type": "application/json", "Authorization": "Bearer " + key},
                  {"model": model, "max_tokens": max_tokens, "temperature": temperature,
                   "messages": [{"role": "system", "content": system},
                                {"role": "user", "content": prompt}]})
        return d["choices"][0]["message"]["content"]

    raise LLMError(f"Unknown provider: {provider}")


def extract_json(text):
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < a:
        raise ValueError("no JSON object in model output")
    return json.loads(text[a:b + 1])


def json_call(conf, system, prompt, max_tokens=4000, temperature=0.6):
    """Call the model and parse JSON; retry once on malformed output."""
    last = None
    for _ in range(2):
        try:
            return extract_json(complete(conf, system, prompt, max_tokens, temperature))
        except (ValueError, json.JSONDecodeError) as e:
            last = e
            prompt += "\n\nYour previous reply was not valid JSON. Reply with ONE valid JSON object only."
    raise LLMError(f"Model did not return valid JSON: {last}")
