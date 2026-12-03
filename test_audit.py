import io
import os
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import sync
from notifications import TZ


class LiveAuditTests(unittest.TestCase):
    def test_audit_cannot_write_or_notify_even_with_apply_enabled(self):
        day = datetime.now(TZ).date() + timedelta(days=1)
        item = dict(id=1, title='Private subject · Private Teacher', teachers='Private Teacher',
                    note='Private note', start=str(day) + ' 10:00:00', end=str(day) + ' 11:30:00')
        old = dict(sync.event_body(item, TZ), id='google1')
        old['extendedProperties']['private']['content_hash'] = 'old'
        old['location'] = 'old room'
        api = MagicMock()
        api.list.return_value.execute.return_value = {'items': [old]}
        service_account = MagicMock()
        build = MagicMock()
        build.return_value.events.return_value = api
        modules = {'google.oauth2': SimpleNamespace(service_account=service_account),
                   'googleapiclient.discovery': SimpleNamespace(build=build)}
        settings = dict(SCHEDULE_TIMEZONE='Europe/Moscow', APPLY='true',
                        GOOGLE_SERVICE_ACCOUNT_JSON='{}', GOOGLE_CALENDAR_ID='private-calendar')
        output = io.StringIO()
        with patch.dict(os.environ, settings, clear=True), patch.dict('sys.modules', modules), \
             patch('sync.get_session'), patch('sync.load_schedule', return_value=[item]), \
             patch('sync.notify_change') as notify, patch('sync.send_telegram') as send, redirect_stdout(output):
            counts = sync.main(audit=True)
        self.assertEqual(counts['patch'], 1)
        for method in (api.insert, api.patch, api.delete, notify, send):
            method.assert_not_called()
        self.assertIn('"pending_notifications": 1', output.getvalue())
        self.assertNotIn('Private', output.getvalue())
        self.assertNotIn('old room', output.getvalue())
        self.assertNotIn('private-calendar', output.getvalue())


class ScopedContentAuditTests(unittest.TestCase):
    def item(self, identifier=1, title='Finance · Private Teacher'):
        return dict(id=identifier, title=title, teachers='Private Teacher', note='Private note',
                    start='2026-12-04 10:00:00', end='2026-12-04 11:30:00', room='201')

    def test_reports_actual_field_mismatch_and_scopes_target(self):
        import json
        item = self.item()
        actual = sync.event_body(item, TZ)
        actual['location'] = '202'
        actual['start'] = {'dateTime': '2026-12-04T07:00:00+00:00'}
        result = sync.audit_calendar_content([item], [actual], TZ, '2026-12-04', 'Finance')
        self.assertEqual(result['compared'], 1)
        self.assertEqual(result['field_mismatches'],
                         dict(summary=0, description=0, location=1, start=0, end=0))
        self.assertEqual(len(result['target_checks']), 1)
        self.assertFalse(result['target_checks'][0]['fields_match']['location'])
        self.assertNotIn('Private', json.dumps(result))
        self.assertNotIn('Finance', json.dumps(result))

    def test_missing_managed_event_cannot_be_satisfied_by_manual_event(self):
        item = self.item()
        manual = sync.event_body(item, TZ)
        manual.pop('extendedProperties')
        result = sync.audit_calendar_content([item], [manual], TZ)
        self.assertEqual(result['missing'], 1)
        self.assertEqual(result['compared'], 0)
        self.assertEqual(result['target_checks'], [])
