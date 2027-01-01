from icalendar import Calendar
from tempfile import NamedTemporaryFile
from pathlib import Path


class ICSInterface:
    def __init__(self, filename, backup=False):
        r"""Initialize ICSInterface

        Parameters
        ----------
        filename : path to ics file
        backup: boolean whether to back up old file before overwriting
        """
        if isinstance(filename, list):
            self.filepaths = [Path(f).resolve() for f in filename]
            self.readonly = True
        else:
            if not Path(filename).exists():
                response = input(
                    f"Input file {filename} does not exist. Create y/n? ")
                if response and response[0].lower() == 'y':
                    with open(filename, 'w') as fp:
                        fp.write(Calendar().to_ical().decode())
                else:
                    raise Exception(f"Input file {filename} does not exist.")
            self.filepaths = [Path(filename).resolve()]
            self.readonly = False
        self.backup = backup
        self.all_events()

    def all_events(self):
        def check_event(event):
            if event.errors:
                print("iCalendar error:\n{:} while parsing\n{:}".format(
                    event.errors, event.to_ical().decode()))
                return False
            else:
                return True
        self.events = []
        self.cache_events = {}
        filecount = 0
        for path in self.filepaths:
            cal = Calendar.from_ical(path.read_text(encoding='utf-8'))
            if not self.readonly:
                self._calendar = cal
            events = [ev for ev in cal.walk('VEVENT') if check_event(ev)]
            self.events += events
            for ev in events:
                uid = ev.decoded('uid')
                if len(self.filepaths) > 1:
                    uid = f"File{filecount}:{uid}"
                self.cache_events[uid] = ev
            filecount += 1
        # As in check_duplicate_uids(), a UID-keyed cache can't write back
        # multiple occurrences of the same event without losing data.
        if len(self.cache_events) < len(self.events):
            self.readonly = True

    def create_event(self, event, vtimezone=None):
        uid = event.decoded('uid')
        self.cache_events[uid] = event

    def update_event(self, event, vtimezone=None):
        uid = event.decoded('uid')
        self.cache_events[uid] = event

    def delete_event(self, uid):
        del self.cache_events[uid]

    def sync(self, vtimezone=None):
        if self.readonly:
            return
        # Only the events loaded into the cache are managed by this backend.
        cal = self._calendar
        cal.subcomponents = [
            component for component in cal.subcomponents
            if component.name != 'VEVENT' or component.errors
        ]
        if vtimezone:
            cal.subcomponents = [
                component for component in cal.subcomponents
                if component.name != 'VTIMEZONE'
                or component.get('tzid') != vtimezone['tzid']
            ]
            cal.add_component(vtimezone)
        for event in self.cache_events.values():
            cal.add_component(event)

        path = self.filepaths[0]
        data = cal.to_ical()
        if self.backup:
            with NamedTemporaryFile(mode='wb', suffix=path.suffix,
                                    prefix=path.name, dir=path.parent,
                                    delete=False) as fp:
                fp.write(path.read_bytes())
        path.write_bytes(data)
        self.all_events()
