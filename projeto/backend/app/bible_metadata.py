"""Metadados de versificação KJV (66 livros); nenhum texto bíblico reproduzido.

Fonte: https://github.com/bkuhl/bible-verse-counts-per-chapter/blob/master/bible.json
Conferir a versificação da edição portuguesa selecionada antes de publicação.
"""
from base64 import b64decode

_BOOKS = [('GEN', 50), ('EXO', 40), ('LEV', 27), ('NUM', 36), ('DEU', 34), ('JOS', 24), ('JDG', 21), ('RUT', 4), ('1SA', 31), ('2SA', 24), ('1KI', 22), ('2KI', 25), ('1CH', 29), ('2CH', 36), ('EZR', 10), ('NEH', 13), ('EST', 10), ('JOB', 42), ('PSA', 150), ('PRO', 31), ('ECC', 12), ('SNG', 8), ('ISA', 66), ('JER', 52), ('LAM', 5), ('EZK', 48), ('DAN', 12), ('HOS', 14), ('JOL', 3), ('AMO', 9), ('OBA', 1), ('JON', 4), ('MIC', 7), ('NAM', 3), ('HAB', 3), ('ZEP', 3), ('HAG', 2), ('ZEC', 14), ('MAL', 4), ('MAT', 28), ('MRK', 16), ('LUK', 24), ('JHN', 21), ('ACT', 28), ('ROM', 16), ('1CO', 16), ('2CO', 13), ('GAL', 6), ('EPH', 6), ('PHP', 4), ('COL', 4), ('1TH', 5), ('2TH', 3), ('1TI', 6), ('2TI', 4), ('TIT', 3), ('PHM', 1), ('HEB', 13), ('JAS', 5), ('1PE', 5), ('2PE', 3), ('1JN', 5), ('2JN', 1), ('3JN', 1), ('JUD', 1), ('REV', 22)]
_COUNTS = b64decode('HxkYGiAWGBYdICAUEhgVEBshJhIiGBRDIiMuFiMrNyAUHx0rJB4XFzkmIiIcIh8WIRoWGRYfFx4ZICMdCjMWHxskEBsZGiQfIRIoJRUrLiYSIxcjIyYdHysmERARIxMeJiQYFC8IOzkhIhAeJRsYISwXNy4iNiIzMR8bWRoXJCMQIS0pMg0gFh0jKR4ZEkEXHygQNio4HSINLiUdMSEZGhQdFiAgEh0XFhQWFRQXHhkWExMaRB0UHjQdDBIYERgPGxojGysXGCEPPwoSHDMJLSIQISQXHxgfKBkjORIoDxkUFB8NHx4wGRYXEhYcJBUWDBURFhsbDxkXNCMXOh4YKg8XHRYsGQwZCx8NGyAnDBkXHRINExsfJyElFx0hKxoWMycZNS4cIhImM0IcHSshIh8iIhguFSsdNRIZGywbIRQdJSQVFRkdJhQpJSUVGhQlFB42NxgrGlEoKCwOLygOER0rGxETCB4TIB8fICIVHhESERYOKhYSHxMXEBYPEw4TIgslFAwVGxwXCRskGxUhGSEbFwtGDRgRFhwkDywLFCAXExNJEiYnJC8fFhcPEQ4OChEgAxYNGhUbHhUWIxYUGRwWIxYQFR0dIh4RGQYOFxwZHygWISUQIRgpHhgiEQYMCAgMChEJFBIHCAYHBQsPMg4JDR8GChYMDgkLDBgLFhYcDCgWDRENCwUaEQsJDhQXEwkGBxcNCwsRDAgMCwoNFAcjJAUYFBwXCgwUSA0TEAgSDA0RBxI0ERAPBRcLDQwJCQUIHBYjLTArDR8HCgoJCBITAh2wBwgJBAgFBgUGCAgDEgMDFRoJCBgNCgcMDxUKFA4JBiEWIxsXIxskEiAfHBkjISEcGB0eHx0jIhwcGxwbIR8SGhYQFAwdERIUCg4REQsQEA0NDh8WGgYeDRkWFSIQBhYgCQ4OBxkGERkSFwwVDR0YIQkUGBEKFiYWCB8dGRwcGQ0PFhoLFw8MEQ0MFQ4VFgsMEwwZGBMlGR8fHiIWGhkXERsWFRUbFw8SDh4oCiYYFhEgGCgsGhYTIBUcEhASFg0eBRwHLycuQCIWFkIWFhwKGxERDhsSCxYZHBcXCD8YIA4xIB8xGxEVJBoVGhIgIR8PJhwXHTEaFBsfGRgXIxUxHiUfHBwbGxUtDQsXBRMPCxAOEQ8MDhAJFCAVDxAPDRsOEQ4PFREKCgsQDQwNDxAUDw0TERQTEg8UDxcVDQoOCw8OFxEMEQ4JFQ4REgYZFxEZMCIdIiYqHjI6JCccGyMeIi4uJzMuS0IULRwjKSs4JSYyNCEsJUgvFFA0JiwnMTI4Pio2OyMjIB8lKzAvJkc4NTMZJDYvRzU7KSo5MiYfGyEaKCofGRovGiUqDzwoKzAeGTQcKSgiHCkmKB4jGxsgLB8gHR8ZFRcZJyEVJBUOFyEbHxAXFQ0UKA0bISIfDSg6GBgREhIVEhAYDxIhFQ4YFR0fGhIXFhUgIRgeHhUXHRcZEgoUDRIcDBESFA8QEBkVEhoRFhAPDxkOEhMQDhQcDRwnKB0ZGxoSERQZGRYTDhUWEgodGBUVDQ4ZFB0WCw4REQ0VCxMREhQIFRIYFQ8bFQ==')
assert len(_BOOKS) == 66 and sum(c for _, c in _BOOKS) == len(_COUNTS) == 1189
assert sum(_COUNTS) == 31102

VERSE_COUNTS: dict[str, tuple[int, ...]] = {}
_offset = 0
for _code, _chapters in _BOOKS:
    VERSE_COUNTS[_code] = tuple(_COUNTS[_offset:_offset + _chapters])
    _offset += _chapters


def valid_reference(book_code: str, chapter: int, verse: int) -> bool:
    chapters = VERSE_COUNTS.get(book_code)
    return chapters is not None and 1 <= chapter <= len(chapters) and 1 <= verse <= chapters[chapter - 1]
