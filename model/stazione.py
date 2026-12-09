from dataclasses import dataclass
# @dataclass genera automaticamente __init__, __repr__ e __eq__ a partire dai campi
# dichiarati sotto. I nomi dei campi coincidono con i nomi delle colonne della tabella stazione
# => per questo nel DAO si può scrivere Stazione(**row), dove row è il
# dizionario restituito dal cursore (chiave = nome colonna, valore = dato).

@dataclass
class Stazione:
    id: int
    nome: str
    localita: str
    altitudine: int
    binari: int
    attiva: int

    def __str__(self): # Usato quando si fa print(stazione) o f"{stazione}"
        return f"[{self.id}] {self.nome} ({self.localita})"
    # Il controller stampa i nodi con f"{n}", quindi è questo formato che si vede a schermo

    def __hash__(self):
        return hash(self.id)

    # PERCHE' SERVE __hash__:
    # i nodi di un grafo vengono memorizzati in dizionari interni, quindi
    # devono essere "hashable" (identificati univocamente). Definiamo l'hash sull'id, che è la chiave primaria:
    # due stazioni con lo stesso id sono la stessa stazione, quindi lo stesso nodo.
