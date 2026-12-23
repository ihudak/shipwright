# Entry-point rules

The file for `gamma check-it` holds the text
before §1, §1 and §3, and in part §4.0 ("never infer").
The file for `gamma check-it` is what the `specs-git` skill's fallback reads.
The file for `gamma look-it` holds §4.1.
The file for `gamma look-it` is what the `specs-git` skill's fallback reads.
The file for `gamma make-it` holds §2.
The file for `gamma make-it` is what the `specs-git` skill's fallback reads.
A request whose second argument names `check-it` or `look-it` reads no entry point's file. A request whose second argument names `make-it` reads its file and executes the entry point from it.
