"""Child process. Read just the SMT body. Emit one small JSON response."""

from fractions import Fraction
import json
import sys


def response(result, diagnostic=None, lam=None):
    return dict(result=result, diagnostic=diagnostic, lam=lam)


def memory(exc):
    return isinstance(exc, MemoryError) or any(
        s in str(exc).lower() for s in ("out of memory", "bad_alloc", "cannot allocate",
                                        "failed to map segment", "memory exhausted"))


def solve(name, text):
    phase = "import"
    try:
        if name == "z3":
            import z3
            solver = z3.Solver()
            phase = "parse"
            solver.from_string(text)
            phase = "check"
            result = str(solver.check())
        elif name == "cvc5":
            import cvc5
            solver = cvc5.Solver()
            solver.setOption("produce-models", "true")
            phase = "parse"
            parser = cvc5.InputParser(solver)
            parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, text, "query")
            symbols = parser.getSymbolManager()
            while True:
                command = parser.nextCommand()
                if command.isNull():
                    break
                if command.getCommandName() not in ("set-logic", "declare-fun",
                                                     "define-fun", "assert"):
                    return response("error", "command")
                if command.invoke(solver, symbols).strip():
                    return response("error", "parse")
            if not parser.done():
                return response("error", "parse")
            phase = "check"
            answer = solver.checkSat()
            result = str(answer)
        else:
            return response("error", "solver")

        if result == "unsat":
            return response(result)
        if result == "unknown":
            reason = solver.reason_unknown() if name == "z3" else answer.getUnknownExplanation()
            return response("unknown", "memory" if memory(reason) else "unknown")
        if result != "sat":
            return response("error", "check")

        phase = "missing_model"
        if name == "z3":
            model = solver.model()
            value = model.eval(z3.Real("lam"), model_completion=True)
            phase = "malformed_model"
            if not z3.is_rational_value(value):
                return response("sat", phase)
            step = Fraction(value.numerator_as_long(), value.denominator_as_long())
        else:
            terms = [t for t in symbols.getDeclaredTerms()
                     if t.hasSymbol() and t.getSymbol() == "lam"]
            if len(terms) != 1:
                return response("sat", phase)
            value = solver.getValue(terms[0])
            phase = "malformed_model"
            if not value.isRealValue():
                return response("sat", phase)
            step = value.getRealValue()
            if type(step) is not Fraction:
                return response("sat", phase)
        return response("sat", lam=str(step))
    except Exception as exc:
        if memory(exc):
            return response("memory", phase)
        return response("sat" if phase.endswith("_model") else "error", phase)


if __name__ == "__main__":
    print(json.dumps(solve(sys.argv[1], sys.stdin.read())))
