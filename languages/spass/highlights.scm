(comment) @comment
(text) @string
(number) @number

((identifier) @keyword.operator
  (#any-of? @keyword.operator "forall" "exists" "equal" "equiv" "implies" "or" "and" "not" "true" "false"))

((identifier) @type
  (#any-of? @type "begin_problem" "end_problem"))

((identifier) @keyword
  (#any-of? @keyword "name" "author" "version" "logic" "status" "description" "date"
    "functions" "predicates" "sorts" "operators" "quantifiers" "formula" "clause" "cnf" "dnf"
    "prop_formula" "prop_clause" "includes" "include" "set_flag" "set_DomPred" "set_precedence"
    "set_ClauseFormulaRelation" "set_selection"))

((identifier) @function
  (#match? @function "^(end_of_list|list_of_[A-Za-z_]+)$"))

((identifier) @constant
  (#any-of? @constant "axioms" "conjectures" "SPASS" "satisfiable" "unsatisfiable" "unknown"))

["(" ")" "[" "]" "{" "}"] @punctuation.bracket
["," "."] @punctuation.delimiter
(punct) @operator
