from imp_ast import VarAexp


class MonitorBlocked(Exception):
    pass


def variables(exp):
    if isinstance(exp, VarAexp):
        return {exp.name}

    names = set()
    for child in vars(exp).values(): # the fields: left, right, exp, ...
        if hasattr(child, "eval"): # a sub-expression
            names |= variables(child)

    return names


class Monitor:
    def __init__(self, labenv, policy, indent_str="    "):
        self.labenv = labenv
        self.policy = policy
        self.stack = []
        self.indent_str = indent_str

    # --- Levels ------------------------------------------------------------
    def gamma(self, name):
        return self.labenv[name] # KeyError if not given

    def lev(self, exp):
        """lev(e) = lub of the levels of the variables in e (bottom if none)."""
        level = self.policy.bottom()
        for v in variables(exp):
            level = self.policy.lub(level, self.gamma(v))
        return level

    def lev_stack(self):
        """lev(st) = lub of the levels on the stack (bottom if empty)."""
        level = self.policy.bottom()
        for l in self.stack:
            level = self.policy.lub(level, l)
        return level

    def show_stack(self):
        return "::".join(list(reversed(self.stack)) + ["e"])

    def log(self, indent, label, extra=""):
        print("%sMONITOR %-8s st = %-8s %s" % (self.indent_str * indent, label, self.show_stack(), extra))

    # --- Monitor transitions -----------------------------------------------
    def branch(self, test, indent=0): # b(t):  st  ->  lev(t) :: st
        self.stack.append(self.lev(test))
        self.log(indent, "b(t)", "pushed lev(%r) = %s" % (test, self.stack[-1]))

    def end(self, indent=0): # f:  l :: st  ->  st
        self.stack.pop()
        self.log(indent, "f")

    def assign(self, name, aexp, indent=0): # (x, a)
        explicit = self.policy.can_flow(self.lev(aexp), self.gamma(name))
        implicit = self.policy.can_flow(self.lev_stack(), self.gamma(name))

        if explicit and implicit:
            self.log(indent, "(%s, a)" % name, "ok")
            return

        why = []
        if not explicit:
            why.append("explicit: lev(a) = %s > G(%s) = %s" % (self.lev(aexp), name, self.gamma(name)))

        if not implicit:
            why.append("implicit: lev(st) = %s > G(%s) = %s" % (self.lev_stack(), name, self.gamma(name)))

        self.log(indent, "(%s, a)" % name, "BLOCKED")
        raise MonitorBlocked("(%s, %r) blocked; %s" % (name, aexp, "; ".join(why)))
