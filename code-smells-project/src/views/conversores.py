from werkzeug.routing import IntegerConverter

MAIOR_ID_SQLITE = 2 ** 63 - 1


class IdConverter(IntegerConverter):
    def to_python(self, value):
        return min(super().to_python(value), MAIOR_ID_SQLITE)
