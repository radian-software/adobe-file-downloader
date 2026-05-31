Simple tool that lets you download all the files the Adobe "Your
files" cloud thingie that the Adobe Scan app uploads into, because
Adobe apparently wants to make it fucking impossible to get your data
out of there.

To set it up, simply login to <https://www.adobe.com/files> in
Firefox, and then run the script. It will grab your session cookies
from the browser automatically.

```
poetry sync
poetry run ./main.py --help
```

It is an incremental synchronization tool, so it will copy down all
your current files from Adobe, but it will also keep track of the
server-side ETags as well as client-side content hashes, and skip
re-downloading files that have not changed on server or client since
the last run. If you don't want all your files, you can also specify a
sub-path, such as `/cloud-content/Adobe Scan` for only Adobe Scan
uploads.

Although Adobe is allergic to any kind of interoperability, their
undocumented internal API is ironically very easy to use, so I
anticipate this tool being relatively stable over time.

If this is missing any documentation, or features that you need, feel
free to write in an issue, I threw it together pretty quick but I
think it should be robust enough to be supportable.
