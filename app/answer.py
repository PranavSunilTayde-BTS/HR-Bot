from app.config import settings


UNAVAILABLE = "The policy or content is unavailable in the indexed HR policy documents."


def extractive_answer(question: str, evidence: list[dict]) -> str:
    # Extractive mode: quote only relevant indexed text. It does not invent policies.
    snippets = []
    seen = set()
    for item in evidence:
        text = " ".join(item["text"].split())
        key = text[:160]
        if key not in seen:
            seen.add(key)
            snippets.append(text[:1200])
    if not snippets:
        return UNAVAILABLE
    joined = "\n\n".join(snippets)
    return f"Based only on the indexed HR policy content:\n\n{joined}"


def llm_answer(question: str, evidence: list[dict]) -> str:
    if settings.llm_provider == "none":
        return extractive_answer(question, evidence)

    try:
        if settings.llm_provider == "openai":
            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key or None, base_url=settings.openai_base_url or None)
            model = settings.openai_model
        elif settings.llm_provider == "azure_openai":
            from openai import AzureOpenAI
            client = AzureOpenAI(
                api_key=settings.azure_openai_api_key,
                api_version=settings.azure_openai_api_version,
                azure_endpoint=settings.azure_openai_endpoint,
            )
            model = settings.azure_openai_deployment
        else:
            return extractive_answer(question, evidence)

        context = "\n\n".join(
            f"Source: {e['metadata']['filename']} | Page {e['metadata']['page']} | {e['metadata']['section']}\n{e['text']}"
            for e in evidence
        )
        prompt = (
            "Answer the HR question using only the policy evidence below. "
            "Do not use outside knowledge. If the evidence does not answer it, say exactly: "
            "The policy or content is unavailable in the indexed HR policy documents.\n\n"
            f"Question: {question}\n\nPolicy evidence:\n{context}"
        )
        response = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}], temperature=0)
        return response.choices[0].message.content.strip()
    except Exception:
        return UNAVAILABLE
