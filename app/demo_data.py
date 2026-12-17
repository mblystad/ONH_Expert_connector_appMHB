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
        (
            "pedagogikk",
            "Demoprofil C",
            "Demofag: pedagogikk",
            ["undervisning", "tilbakemelding", "vurdering"],
            "I undervisningen kombineres formativ vurdering, korte faglige "
            "tilbakemeldinger og tilpassede oppgaver for elever.",
        ),
        (
            "nevrobiologi",
            "Demoprofil D",
            "Demofag: nevrobiologi",
            ["hjerne", "synapse", "søvn"],
            "Kildeteksten forklarer synaptisk plastisitet, kommunikasjon mellom "
            "nerveceller og søvnens rolle i restitusjon.",
        ),
        (
            "personvern",
            "Demoprofil E",
            "Demofag: dataetikk",
            ["personvern", "samtykke", "dataminimering"],
            "Profilens fiktive kurs dekker personvern, informert samtykke og "
            "dataminimering ved behandling av digitale opplysninger.",
        ),
        (
            "sosialpsykologi",
            "Demoprofil F",
            "Demofag: sosialpsykologi",
            ["empati", "gruppepress", "prososial"],
            "Fagområdet dekker empati, gruppepress, prososial atferd og hvorfor "
            "mennesker hjelper hverandre i grupper.",
        ),
        (
            "programmering",
            "Demoprofil G",
            "Demofag: programmering",
            ["python", "programmering", "testing"],
            "Denne profilen underviser i Python-programmering, enhetstesting, "
            "versjonskontroll og automatisering av arbeidsflyt med skript.",
        ),
        (
            "folkehelse",
            "Demoprofil H",
            "Demofag: folkehelse",
            ["folkehelse", "forebygging", "levevaner"],
            "Her beskrives forebygging, levevaner, helseatferd og planlegging av "
            "folkehelsetiltak for ulike befolkningsgrupper.",
        ),
    )
    documents = {}
    for slug, name, department, tags, text in records:
        url = f"/demo/profiles/{slug}"
        profile = StaffProfile(name, department, url, [url], tags)
        documents[slug] = StaffDocument(profile, [PageContent(url, name, text)])
    return documents
