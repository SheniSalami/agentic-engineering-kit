# Outside code in the design kit

The parts are new work under the kit's MIT licence. They call these open libraries,
which the person installs with `npm install` in this folder (versions pinned in
`package.json`). `gallery.html` holds a bundled copy of them, so this notice travels with it.

| Package | Licence | Copyright |
|---|---|---|
| react, react-dom, scheduler | MIT | Copyright (c) Meta Platforms, Inc. and affiliates |
| @radix-ui/react-* (Checkbox, Dialog, DropdownMenu, Select, Slot, Switch, Tabs, Tooltip, and their helpers) | MIT | Copyright (c) 2022 WorkOS |
| @floating-ui/core, dom, react-dom, utils | MIT | Copyright (c) 2021-present Floating UI contributors |
| react-remove-scroll, react-remove-scroll-bar, react-style-singleton, use-callback-ref, use-sidecar, get-nonce | MIT | Copyright (c) 2017-2025 Anton Korzunov |
| detect-node-es | MIT | Copyright (c) 2017 Ilya Kantor |
| tslib | 0BSD | Copyright (c) Microsoft Corporation |

Build tools only (not in any page): esbuild (MIT), TypeScript (Apache-2.0).

The format of DESIGN.md is Google Labs' DESIGN.md format (Apache-2.0,
https://github.com/google-labs-code/design.md). This kit follows the format; it holds
none of its text or code.

## The MIT licence (for every MIT package above)

Permission is hereby granted, free of charge, to any person obtaining a copy of this
software and associated documentation files (the "Software"), to deal in the Software
without restriction, including without limitation the rights to use, copy, modify,
merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to the following
conditions:

The above copyright notice and this permission notice shall be included in all copies
or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE
FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.

## The 0BSD licence (tslib)

Permission to use, copy, modify, and/or distribute this software for any purpose with or
without fee is hereby granted.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO
THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT
SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR
ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION
OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE
USE OR PERFORMANCE OF THIS SOFTWARE.
