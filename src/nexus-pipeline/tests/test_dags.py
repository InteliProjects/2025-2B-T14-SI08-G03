import unittest
from airflow.models import DagBag
import os

class TestDagIntegrity(unittest.TestCase):
    def setUp(self):
        self.dagbag = DagBag(dag_folder=os.path.abspath("dags"), include_examples=False)

    def test_dags_load_no_errors(self):
        """Verify that all DAGs load without import errors."""
        import_errors = self.dagbag.import_errors
        if import_errors:
            print("DAG Import Errors:", import_errors)
        self.assertEqual(len(import_errors), 0, f"DAG import errors: {import_errors}")

    def test_dag_structure(self):
        """Verify specific DAGs exist and have tasks."""
        expected_dags = ['bronze_layer', 'silver_layer', 'gold_layer', 'full_pipeline']
        for dag_id in expected_dags:
            with self.subTest(dag_id=dag_id):
                self.assertIn(dag_id, self.dagbag.dags)
                dag = self.dagbag.dags[dag_id]
                self.assertGreater(len(dag.tasks), 0)
