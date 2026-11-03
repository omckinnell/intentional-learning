"""Turning source texts into citable passages.

fetch: download a source, strip the distributor's boilerplate, cut to the work itself and save
       it under content/texts/ (committed, so loading never needs the network).
parse: split a saved text into passages with stable citations, following its manifest entry.
load:  write passages and source metadata to the database.
"""
