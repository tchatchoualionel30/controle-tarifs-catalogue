import unittest
from decimal import Decimal
from catalogue import unit,build,delta,money
from io_local import read,OUT

class Catalogue(unittest.TestCase):
    def setUp(self):
        self.model=build()
        self.rows=self.model['rows']

    def test_temoins(self):
        r=self.rows[0]
        self.assertEqual(r['sku'],'000001')
        self.assertEqual(money(r['ancien_unitaire']),Decimal('1.50'))
        self.assertEqual(money(r['prix_unitaire_eur']),Decimal('1.00'))
        self.assertAlmostEqual(r['variation'],-100/3)
        self.assertEqual(r['etat'],'À valider')
        self.assertEqual(unit('18,90',3),Decimal('6.30'))

    def test_anomalies(self):
        self.assertIsNone(self.rows[1]['prix_unitaire_eur'])
        self.assertIn('Colisage invalide',self.rows[1]['motif'])
        for idx,motif in [(2,'EAN partagé'),(3,'EAN partagé'),(4,'Devise incompatible'),
                          (5,'Champ absent'),(6,'Unité incompatible'),(7,'EAN invalide'),
                          (8,'Période invalide'),(9,'Chevauchement'),(-1,'Chevauchement')]:
            self.assertIn(motif,self.rows[idx]['motif'])
            self.assertEqual(self.rows[idx]['etat'],'Bloqué')

    def test_separation_fournisseurs(self):
        self.assertEqual(self.rows[0]['sku'],self.rows[60]['sku'])
        self.assertNotEqual(self.rows[0]['article'],self.rows[60]['article'])

    def test_decisions(self):
        first,ledger=delta(self.model)
        second,new=delta(self.model,approvals=[2,3],ledger=ledger)
        self.assertEqual(len(second),1)
        self.assertEqual(second[0]['sku'],'000001')
        self.assertFalse(any(x['operation']=='Inchangé' for x in first))
        self.assertEqual(len(new),len(ledger)+1)

    def test_rejeu(self):
        initial,journal=delta(self.model)
        retry,after=delta(build(),ledger=journal)
        self.assertEqual(retry,[])
        self.assertEqual(after,journal)
        self.assertEqual(read('rejeu',OUT),[])
        for name,kind in [('creations','Création'),('modifications','Modification')]:
            self.assertEqual(len(read(name,OUT)),sum(x['operation']==kind for x in initial))
