# SPASS for Zed

Syntax highlighting, snippets and a run task for the SPASS theorem prover's
DFG format (`.dfg`, `.sps`, `.spass`, `.p`).

- Highlighting via [tree-sitter-spass](https://github.com/gioelerosana/tree-sitter-spass)
- Snippets (`begin_problem`, `forall`, `implies`, ...)
- Completion of the functions and predicates declared in `list_of_symbols`,
  with one tab stop per argument (`uccide` -> `uccide(_, _)`); needs `python3`
  in your PATH
- Task `Run SPASS: <file>` (needs `SPASS` in your PATH)

Inspired by the [Spaß VS Code extension](https://github.com/Ghiiso/Spass-VS-Code-extension)
by Davide Ghisolfi, from which the snippets are derived (MIT).
