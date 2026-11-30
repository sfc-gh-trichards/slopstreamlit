# Third-party notices

## Slopstrap v4.2.0

`src/slopstreamlit/static/slopstrap.css` and `src/slopstreamlit/static/slopstrap.js` are vendored unmodified from
Slopstrap by Mike Lacher (https://slopstrap.mikelacher.com/, download `dist/slopstrap.zip`, files dated 2026-11-20).
Both files declare "MIT License" in their headers. Slopstrap's own README is kept at
`src/slopstreamlit/static/third_party/SLOPSTRAP_README.md`.

slopstreamlit escapes `<` characters in these files at load time (see `_engine.sanitizer_safe`) so they survive
Streamlit's HTML sanitizer; the files on disk are byte-for-byte the originals.

The release archive does not include a separate LICENSE file, so the standard MIT terms are reproduced here:

> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
> documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
> rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
> persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
> Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
> WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
> COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
> OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
