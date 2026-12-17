"""Fictional profiles for the credential-free local demonstration."""

from .match_engine import PageContent, StaffDocument, StaffProfile


def load_demo_documents() -> dict[str, StaffDocument]:
    records = (
        (
            "psykologi",
            "Demoprofil A",
            "Demofag: psykologi",
            ["hukommelse", "oppmerksomhet", "læring"],
            "Denne fiktive profilen viser undervisning om hukommelse, "
            "oppmerksomhet og læring i klasserommet.",
        ),
        (
            "metode",
            "Demoprofil B",
            "Demofag: forskningsmetode",
            ["statistikk", "utvalgsmetode", "replikasjon"],
            "Denne fiktive profilen viser undervisning om statistikk, "
            "utvalgsmetode og replikasjon i samfunnsvitenskap.",
        ),
    )
    documents = {}
    for slug, name, department, tags, text in records:
        url = f"/demo/profiles/{slug}"
        profile = StaffProfile(name, department, url, [url], tags)
        documents[slug] = StaffDocument(profile, [PageContent(url, name, text)])
    return documents
