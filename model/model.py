from collections import deque
import networkx as nx
from database.dao import DAO



class Model:
    def __init__(self):
        self.G = nx.Graph()
        # Grafo NON orientato e NON pesato: nx.Graph().
        # Non orientato = un arco A-B vale anche come B-A (una tratta si percorre
        # nei due sensi). Non pesato = ignoro distanza e durata

        self.lista_stazioni = []
        self.dizionario_stazioni = {} # Dizionario  id -> oggetto Stazione  (vedi build_graph per il perché)
        self.collegamenti = None

    def build_graph(self, year: int):
        """
        Costruisce il grafo (self.G) delle stazioni considerando solo le tratte
        con campo `anno` <= year passato come argomento.
        Quindi il grafo avrà solo i nodi che appartengono almeno ad una tratta, non tutti quelli disponibili.
        :param year: anno limite fino al quale selezionare le tratte da includere.
        """
        # TODO

        self.G.clear()
        # Svuoto il grafo: se l'utente preme "Calcola tratte" più volte con anni
        # diversi, non devono restare nodi e archi del calcolo precedente.
        self.dizionario_stazioni = {}

        # 1) Leggo tutte le stazioni dal DB (oggetti Stazione).
        self.lista_stazioni = DAO.leggi_tutte_stazioni()

        # 2) Costruisco il dizionario  id -> Stazione.
        # PERCHE': le tratte contengono solo id (numeri), ma i nodi del grafo devono
        # essere oggetti Stazione (il controller usa s.id e s.nome, e stampa il
        # nodo con __str__). Il dizionario traduce un id nel suo oggetto in modo
        # immediato, senza cercare nella lista a ogni tratta.
        for s in self.lista_stazioni:  # Dalla lista costruisco anche il dizionario
            self.dizionario_stazioni[s.id] = s

        # 3) Leggo le tratte valide per l'anno scelto (id_stazione1, id_stazione2).
        self.collegamenti = DAO.leggi_tutte_tratte(year)

        # 4) Per ogni tratta aggiungo un arco tra le due stazioni.
        # PERCHE' SOLO add_edge (e non add_nodes_from con tutte le stazioni):
        # add_edge aggiunge automaticamente i nodi se non sono ancora presenti.
        # Quindi nel grafo entrano SOLO le stazioni con almeno una tratta,
        # come richiede la traccia. Le altre restano fuori.
        for c in self.collegamenti:
            s1 = self.dizionario_stazioni[c["id_stazione1"]]
            s2 = self.dizionario_stazioni[c["id_stazione2"]]
            self.G.add_edge(s1, s2)

        print(self.G.number_of_nodes(), self.G.number_of_edges())

    def get_nodes(self):
        """
        Restituisce la lista delle stazioni presenti nel grafo (non tutte quelle
        del DB).
        :return: lista delle stazioni presenti nel grafo.
        Il controller la usa per l'elenco con i gradi e per riempire il dropdown.
        G.nodes() è una "vista", list() la trasforma in una lista vera.
        """
        # TODO

        return list(self.G.nodes())

    def get_num_neighbors(self, node):
        """
        Restituisce il grado (numero di vicini diretti) del nodo stazione.
        :param node: una stazione (cioè un nodo del grafo)
        :return: numero di vicini diretti del nodo indicato
        """
        # TODO

        return self.G.degree(node)
        # Grado di un nodo = numero di archi che partono da lui = numero di stazioni collegate direttamente.
        # G.degree(node) restituisce già un numero
        # (G.neighbors(node) invece restituirebbe un iteratore, non un numero)

    def get_num_connected_components(self):
        """
        Restituisce il numero di componenti connesse del grafo.
        :return: numero di componenti connesse
        """
        # TODO
        return len(list(nx.connected_components(self.G)))
        # Componente connessa = gruppo di nodi in cui da ognuno si arriva a tutti gli
        # altri passando per gli archi (una "isola" della rete).
        # nx.connected_components(G) è un GENERATORE: produce un insieme di nodi per
        # componente, una alla volta. Per contarle lo trasformo in lista con list() e poi uso len().

    def get_reachable(self, start):
        """
        Deve eseguire almeno 2 delle 3 tecniche indicate nella traccia:
        * Metodi NetworkX: `dfs_tree()`, `bfs_tree()`
        * Algoritmo ricorsivo DFS
        * Algoritmo iterativo
        per ottenere l'elenco di stazioni raggiungibili da `start` e deve restituire uno degli elenchi calcolati.
        :param start: nodo di partenza, da non considerare nell'elenco da restituire.

        ESEMPIO
        a = self.get_reachable_bfs_tree(start)
        b = self.get_reachable_iterative(start)
        b = self.get_reachable_recursive(start)

        return a
        """
        # TODO

        # Stazioni raggiungibili da `start` = componente connessa di start, senza start.
        # La traccia chiede almeno 2 tecniche: qui le provo tutte e 3 e le confronto.

        metodo1 = self.get_reachable_dfs_tree(start)
        metodo2 = self.get_reachable_iterative(start)
        metodo3 = self.get_reachable_recursive(start)

        # Confronto con i SET: le tre liste hanno gli stessi elementi ma l'ordine
        # può cambiare, e con == tra liste basterebbe un ordine diverso per
        # risultare "diverse". Nei set l'ordine non conta.
        if (set(metodo1) == set(metodo2)) and (set(metodo2) == set(metodo3)):
            print("metodo 1 = metodo 2 = metodo 3")
        else:
            print("i metodi danno risultati diversi")
        return metodo1

    # ---------------------------------------------------------------------------
    # TECNICA 1: metodo di NetworkX
    # ---------------------------------------------------------------------------
    def get_reachable_dfs_tree(self, start):
        # dfs_tree(G, start) restituisce un nuovo grafo (un albero) con start e tutti
        # i nodi raggiungibili da start, cioè la sua componente connessa
        albero = nx.dfs_tree(self.G, start)
        lista = list(albero.nodes())

        # start è il primo nodo inserito nell'albero: lista[1:] lo scarta
        return lista[1:]

    # ---------------------------------------------------------------------------
    # TECNICA 2: algoritmo iterativo (visita in ampiezza, con coda)
    # ---------------------------------------------------------------------------
    def get_reachable_iterative(self, start):
        # visitati: nodi già scoperti, per non riscoprirli
        visitati = set()
        visitati.add(start)

        # da_visitare: nodi scoperti di cui devo ancora guardare i vicini
        # deque = coda efficiente: popleft() toglie dall'inizio
        da_visitare = deque([start])

        while da_visitare: # Si ferma quando non ci sono più nodi da esplorare
            nodo = da_visitare.popleft()
            for vicino in self.G.neighbors(nodo):
                # Se il vicino è nuovo lo segno come visitato e lo metto in coda.
                if vicino not in visitati:
                    visitati.add(vicino)
                    da_visitare.append(vicino)

        # visitati contiene tutta la componente connessa, compreso start: lo tolgo
        visitati.remove(start)
        return list(visitati) # list() perché il controller si aspetta una lista (usa len() e la scorre)

    # ---------------------------------------------------------------------------
    # TECNICA 3: DFS ricorsiva (visita in profondità)
    # ---------------------------------------------------------------------------
    def get_reachable_recursive(self, start):
        visitati = set()
        elenco_nodi = []

        def ricorsione(nodo):
            # Segno il nodo come visitato e lo registro nell'elenco
            visitati.add(nodo)
            elenco_nodi.append(nodo)

            # Mi "inoltro" in profondità su ogni vicino non ancora visitato.
            # Il caso base è implicito: quando tutti i vicini sono già visitati il
            # ciclo non richiama nulla e la funzione ritorna.
            # PERCHE' SERVE `visitati`: i grafi non orientati hanno cicli (triangolo
            # A-B, B-C, C-A) e ogni arco si può percorrere nei due sensi (da A vado
            # a B, e da B potrei tornare ad A). Senza il set si andrebbe avanti all'infinito
            for vicino in self.G.neighbors(nodo):
                if vicino not in visitati:
                    ricorsione(vicino)

        ricorsione(start)
        elenco_nodi.remove(start) # remove() modifica la lista sul posto e restituisce None: per questo
        # va chiamata su una riga e il return sta su quella dopo.

        return elenco_nodi