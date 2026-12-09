from database.DB_connect import DBConnect
from model.stazione import Stazione


class DAO:
    """
        Implementare tutte le funzioni necessarie a interrogare il database.
        """
    # TODO
    """
        DAO = Data Access Object.
        Contiene SOLO le query al database: nessuna logica del grafo.
        Il model chiama questi metodi e si occupa di costruire il grafo.
        I metodi sono @staticmethod perché non serve creare un'istanza di DAO:
        si chiamano direttamente con DAO.nome_metodo().
        """

    @staticmethod
    def leggi_tutte_stazioni():
        """ Legge tutte le stazioni dal DB.
            :return: lista di oggetti Stazione.
                """

        conn = DBConnect.get_connection()
        # dictionary=True: ogni riga arriva come dizionario {nome_colonna: valore}
        # invece che come tupla, quindi si può fare Stazione(**row)
        cursore = conn.cursor(dictionary=True)
        query = """SELECT * FROM stazione"""
        cursore.execute(query)

        result = []
        for row in cursore:
            # **row "spacchetta" il dizionario nei parametri con lo stesso nome del
            # costruttore di Stazione (id, nome, localita, altitudine, binari, attiva).
            s = Stazione(**row)
            result.append(s)

        cursore.close()
        conn.close()

        return result

    @staticmethod
    def leggi_tutte_tratte(anno):
        """
            Legge le tratte inaugurate fino all'anno indicato (compreso).
            :param anno: anno limite scelto dall'utente
            :return: lista di dizionari {"id_stazione1": ..., "id_stazione2": ...}
            """
        conn = DBConnect.get_connection()
        cursore = conn.cursor(dictionary=True)

        query = """ SELECT id_stazione1, id_stazione2 
                    FROM tratta
                    WHERE anno <= %s"""
        # WHERE anno <= %s  (e NON "=") perché il grafo rappresenta la rete
        # "fino all'anno indicato": contano anche le tratte degli anni precedenti.
        # Il filtro è fatto in SQL (non in Python): il DB restituisce solo le righe
        # che servono, quindi si trasferiscono meno dati.
        # Servono solo i due id: il grafo è NON pesato, quindi distanza, durata e
        # tipo non mi interessano.
        cursore.execute(query, (anno, )) # %s è un segnaposto: il valore si passa a parte, in una tupla (anno, ))

        result = []
        for row in cursore:
            result.append(row)

        cursore.close()
        conn.close()

        return result