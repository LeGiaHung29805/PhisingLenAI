"""Post-development experiment. Rerank evidence, never write facts from lexical cues."""

from phisinglenai.knowledge.hybrid import fold

from .search import Ranking, read_table

CONCEPTS_PIN = "92204c66a5335db2e813eabb1202a6371ecb32f726375ffb49219f7e94ba0e4d"


def concepts(text, axes):
    hits = [{p for p in values.split("|") if " " + p + " " in text}
            for values in axes.values()]
    if not all(hits):
        return 0
    # A single ambiguous cue cannot qualify for both roles.
    distinct = set.union(*hits)
    return len(distinct) if len(distinct) > 1 else 0


class IntentRanking(Ranking):
    """An object plus an action cue must agree in the current, already scoped turn."""

    def __init__(self, docs):
        super().__init__(docs, "stage")
        self.concepts = read_table("concepts.tsv", CONCEPTS_PIN, "key")
        if self.concepts.keys() != docs.keys():
            raise ValueError("Incomplete object/action vocabulary")

    def select(self, topic, product, utterance):
        epoch, ranks = super().select(topic, product, utterance)
        text = " " + fold(utterance) + " "
        evidence = {key: concepts(text, self.concepts[key]) for key in ranks}
        if not any(evidence.values()):
            return epoch, ()
        # Keep lower-ranked candidates for review. An ID is not permission to cite.
        return epoch, tuple(sorted(ranks, key=lambda key: -evidence[key]))
