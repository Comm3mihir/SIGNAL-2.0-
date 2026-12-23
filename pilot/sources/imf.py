from .datasets import sdmx


def parse(raw):
    return sdmx(raw, "imf")
