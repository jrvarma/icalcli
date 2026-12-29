from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from icalendar import Calendar, Event, Timezone

from icalcli import ICSInterface


CALENDAR = b"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Example//Calendar//EN
X-WR-CALNAME:Team
BEGIN:VTODO
UID:task
DTSTAMP:20260102T120000Z
SUMMARY:Send invoice
END:VTODO
BEGIN:VJOURNAL
UID:journal
DTSTAMP:20260102T120000Z
SUMMARY:Meeting notes
END:VJOURNAL
END:VCALENDAR
"""


class FileSyncTest(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'team.ics'
        self.path.write_bytes(CALENDAR)

    def read_calendar(self):
        return Calendar.from_ical(self.path.read_bytes())

    def test_sync_without_events_keeps_calendar_and_other_components(self):
        ICSInterface(self.path).sync()
        self.assertEqual(self.read_calendar().to_ical(),
                         Calendar.from_ical(CALENDAR).to_ical())

    def test_edit_then_delete_preserves_tasks_and_journal(self):
        backend = ICSInterface(self.path)
        event = Event.from_ical(
            'BEGIN:VEVENT\nUID:meeting\nDTSTAMP:20260102T120000Z\n'
            'DTSTART:20260102T130000Z\nSUMMARY:Review\nEND:VEVENT\n')
        backend.create_event(event)
        backend.sync()
        event = backend.events[0]
        event['summary'] = 'Rescheduled'
        backend.update_event(event)
        backend.sync()
        events = self.read_calendar().walk('VEVENT')
        self.assertEqual([e['summary'] for e in events], ['Rescheduled'])
        backend.delete_event('meeting')
        backend.sync()
        self.assertEqual(self.read_calendar().to_ical(),
                         Calendar.from_ical(CALENDAR).to_ical())

    def test_sync_replaces_only_the_configured_time_zone(self):
        def zone(name, offset):
            return Timezone.from_ical(
                f'BEGIN:VTIMEZONE\nTZID:{name}\nBEGIN:STANDARD\n'
                f'DTSTART:19700101T000000\nTZOFFSETFROM:{offset}\n'
                f'TZOFFSETTO:{offset}\nEND:STANDARD\nEND:VTIMEZONE\n')

        cal = self.read_calendar()
        other = zone('Other', '+0100')
        cal.add_component(other)
        cal.add_component(zone('Local', '+0200'))
        self.path.write_bytes(cal.to_ical())
        backend = ICSInterface(self.path)
        replacement = zone('Local', '+0300')
        backend.sync(replacement)
        backend.sync(replacement)
        self.assertCountEqual(
            [z.to_ical() for z in self.read_calendar().walk('VTIMEZONE')],
            [other.to_ical(), replacement.to_ical()])

    def test_first_backup_contains_original_bytes(self):
        ICSInterface(self.path, backup=True).sync()
        backup, = set(self.path.parent.iterdir()) - {self.path}
        self.assertEqual(backup.read_bytes(), CALENDAR)

    def test_readonly_sync_leaves_file_untouched(self):
        ICSInterface([self.path]).sync()
        self.assertEqual(self.path.read_bytes(), CALENDAR)

    def test_sync_does_not_collapse_recurrence_overrides(self):
        cal = self.read_calendar()
        cal.add_component(Event.from_ical(
            'BEGIN:VEVENT\nUID:series\nDTSTAMP:20260102T120000Z\n'
            'DTSTART:20260102T130000Z\nRRULE:FREQ=DAILY;COUNT=3\nEND:VEVENT\n'))
        cal.add_component(Event.from_ical(
            'BEGIN:VEVENT\nUID:series\nDTSTAMP:20260102T120000Z\n'
            'RECURRENCE-ID:20260103T130000Z\nDTSTART:20260103T140000Z\n'
            'END:VEVENT\n'))
        original = cal.to_ical()
        self.path.write_bytes(original)
        ICSInterface(self.path).sync()
        self.assertEqual(self.path.read_bytes(), original)
