# Outside code in the design kit

The parts are new work under the kit's MIT licence. They call these open libraries,
which the person installs with `npm install` in this folder (versions pinned in
`package.json`). `gallery.html` holds a bundled copy of them, so this notice travels with it.

One row per package in the bundle. `tools/build_gallery.py` reads esbuild's list of what it
bundled and refuses to build when a package has no row, when a version or licence differs,
or when a copyright holder named anywhere in the package is missing from its row.

| Package | Version | Licence | Copyright |
|---|---|---|---|
| @floating-ui/core | 1.8.1 | MIT | Copyright (c) 2021-present Floating UI contributors |
| @floating-ui/dom | 1.8.1 | MIT | Copyright (c) 2021-present Floating UI contributors |
| @floating-ui/react-dom | 2.1.10 | MIT | Copyright (c) 2021-present Floating UI contributors |
| @floating-ui/utils | 0.2.13 | MIT | Copyright (c) 2021-present Floating UI contributors |
| @radix-ui/react-arrow | 1.1.20 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-checkbox | 1.4.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-collection | 1.2.3 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-compose-refs | 1.1.7 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-context | 1.3.2 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-dialog | 1.3.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-direction | 1.2.2 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-dismissable-layer | 1.2.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-dropdown-menu | 2.2.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-focus-guards | 1.2.2 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-focus-scope | 1.3.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-id | 1.1.6 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-menu | 2.2.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-popper | 1.4.3 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-portal | 1.2.3 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-presence | 1.1.13 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-primitive | 2.2.3 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-roving-focus | 1.2.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-select | 2.4.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-slot | 1.5.3 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-switch | 1.4.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-tabs | 1.2.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-tooltip | 1.4.4 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-use-callback-ref | 1.1.7 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-use-controllable-state | 1.3.3 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-use-effect-event | 0.0.7 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-use-is-hydrated | 0.1.5 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-use-layout-effect | 1.1.6 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-use-size | 1.1.7 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/react-visually-hidden | 1.2.16 | MIT | Copyright (c) 2022 WorkOS |
| @radix-ui/utils | 0.0.5 | MIT | Copyright (c) 2022 WorkOS; holds a fork of aria-hidden, Copyright (c) 2017 Anton Korzunov (MIT), and code lifted from Ariakit, Copyright (c) AriaKit (MIT) |
| detect-node-es | 1.1.0 | MIT | Copyright (c) 2017 Ilya Kantor |
| get-nonce | 1.0.1 | MIT | Copyright (c) 2020 Anton Korzunov |
| react | 19.3.1 | MIT | Copyright (c) Meta Platforms, Inc. and affiliates. |
| react-dom | 19.3.1 | MIT | Copyright (c) Meta Platforms, Inc. and affiliates.; the package also holds MurmurHash3, Copyright (c) 2011 Gary Court (MIT), in its server files only, which this bundle does not use |
| react-remove-scroll | 2.7.2 | MIT | Copyright (c) 2017 Anton Korzunov |
| react-remove-scroll-bar | 2.3.9 | MIT | Copyright (c) 2025 Anton Korzunov |
| react-style-singleton | 2.2.3 | MIT | Copyright (c) 2017 Anton Korzunov |
| scheduler | 0.28.0 | MIT | Copyright (c) Meta Platforms, Inc. and affiliates. |
| tslib | 2.9.1 | 0BSD | Copyright (c) Microsoft Corporation. |
| use-callback-ref | 1.3.3 | MIT | Copyright (c) 2017 Anton Korzunov |
| use-sidecar | 1.1.3 | MIT | Copyright (c) 2017 Anton Korzunov |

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
