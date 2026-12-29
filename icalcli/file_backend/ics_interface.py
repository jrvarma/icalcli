from icalendar import Calendar
from tempfile import NamedTemporaryFile
from pathlib import Path


def decode_if_bytes(string_or_bytes):
    # Version 7 of iCalendar made a breaking change
    # The return type of text properties was changed from bytes to string
    # To work with both old and new versions of iCalendar and to guard
    # against any future change in the return value of calendar.to_ical()
    # which still returns bytes, we apply decode only after confirming that
    # the value is bytes
    if isinstance(string_or_bytes, bytes):
        return string_or_bytes.decode()
    return string_or_bytes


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
        self.ics = []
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
            with open(path, 'r') as fp:
                cal = Calendar.from_ical(fp.read())
            events = [ev for ev in cal.walk('VEVENT') if check_event(ev)]
            self.events += events
            for ev in events:
                uid = decode_if_bytes(ev.decoded('uid'))
                if len(self.filepaths) > 1:
                    uid = f"File{filecount}:{uid}"
                self.cache_events[uid] = ev
            filecount += 1

    def create_event(self, event, vtimezone=None):
        uid = decode_if_bytes(event.decoded('uid'))
        self.cache_events[uid] = event

    def update_event(self, event, vtimezone=None):
        uid = decode_if_bytes(event.decoded('uid'))
        self.cache_events[uid] = event

    def delete_event(self, uid):
        del self.cache_events[uid]

    def sync(self, vtimezone=None):
        if self.readonly:
            return
        if self.backup:
            with NamedTemporaryFile(mode='w',
                                    suffix=self.filepaths[0].suffix,
                                    prefix=self.filepaths[0].name,
                                    dir=self.filepaths[0].parent,
                                    delete=False) as fp:
                fp.write(self.ics)
        cal = Calendar()
        for event in self.cache_events.values():
            cal.add_component(event)
        if vtimezone:
            cal.add_component(vtimezone)
        self.ics = cal.to_ical().decode()
        with open(self.filepaths[0], 'w') as fp:
            fp.write(self.ics)
        self.all_events()
