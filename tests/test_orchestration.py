"""Offline tests for orchestration adapter; no Airflow or database required."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('lab04_runtime', ROOT / 'airflow/run_job.py')
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


class AdapterTests(unittest.TestCase):
    def test_subprocess_propagates_failures(self):
        with patch.object(runtime.subprocess, 'run') as run:
            runtime.execute(['example'])
            self.assertTrue(run.call_args.kwargs['check'])

    def test_normal_ingestion(self):
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(runtime, 'MARKER', Path(tmp) / 'marker'), \
             patch.object(runtime, 'run_etl') as etl:
            runtime.ingest()
            etl.assert_called_once_with('backfill', '--start-month', '2024-01',
                                        '--end-month', '2024-03')

    def test_failure_marker_persists(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / 'marker'
            marker.touch()
            with patch.object(runtime, 'MARKER', marker), \
                 patch.object(runtime, 'run_etl', side_effect=RuntimeError('failure')) as etl:
                with self.assertRaises(RuntimeError):
                    runtime.ingest()
                etl.assert_called_once_with('load', '--month', '2024-01',
                                            '--force', '--fail-after-delete')
            self.assertTrue(marker.exists())
