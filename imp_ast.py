# Copyright (c) 2011, Jay Conrod.
# All rights reserved.

# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright
#       notice, this list of conditions and the following disclaimer in the
#       documentation and/or other materials provided with the distribution.
#     * Neither the name of Jay Conrod nor the
#       names of its contributors may be used to endorse or promote products
#       derived from this software without specific prior written permission.

# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
# ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL JAY CONROD BE LIABLE FOR ANY
# DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
# (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
# ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

from equality import *

INDENT = "    "
PRINT_EXPRS = True
MONITOR = None

def print_expr(line):
    if PRINT_EXPRS:
        print(line)

def stmt_pln(stmt, env, indent):
    return INDENT*indent + "< " + repr(stmt) + ", " + str(env) + " > --> "

def expr_pln(exp, env, indent):
    return INDENT*indent + "[[ " + repr(exp) + ", " + str(env) + " ]] = "

def lab_pln(node, lab, indent):
    return INDENT*indent + repr(node) + ": " + lab

class Statement(Equality):
    pass

class Aexp(Equality):
    pass

class Bexp(Equality):
    pass

class AssignStatement(Statement):
    def __init__(self, name, aexp):
        self.name = name
        self.aexp = aexp

    def __repr__(self):
        return 'AssignStatement(%s, %s)' % (self.name, self.aexp)

    def eval(self, env, indent=0):
        toprint = stmt_pln(self, env, indent)

        if MONITOR: MONITOR.assign(self.name, self.aexp, indent)  # lab05: label (x, a)

        value = self.aexp.eval(env, indent+1)
        env[self.name] = value
        print(toprint + str(env))

    def classify(self, labenv, policy, indent=0):
        lab_aexp = self.aexp.classify(labenv, policy, indent+1) # unused for now, useful to check policies
        lab = labenv[self.name]
        print(lab_pln(self, lab, indent))
        return lab

class CompoundStatement(Statement):
    def __init__(self, first, second):
        self.first = first
        self.second = second

    def __repr__(self):
        return 'CompoundStatement(%s, %s)' % (self.first, self.second)

    def eval(self, env, indent=0):
        toprint = stmt_pln(self, env, indent)
        self.first.eval(env, indent+1)
        self.second.eval(env, indent+1)
        print(toprint + str(env))

    def classify(self, labenv, policy, indent=0):
        lab1 = self.first.classify(labenv, policy, indent+1)
        lab2 = self.second.classify(labenv, policy, indent+1)
        lab = policy.glb(lab1, lab2)
        print(lab_pln(self, lab, indent))
        return lab

class IfStatement(Statement):
    def __init__(self, condition, true_stmt, false_stmt):
        self.condition = condition
        self.true_stmt = true_stmt
        self.false_stmt = false_stmt

    def __repr__(self):
        return 'IfStatement(%s, %s, %s)' % (self.condition, self.true_stmt, self.false_stmt)

    def eval(self, env, indent=0):
        toprint = stmt_pln(self, env, indent)

        if MONITOR: MONITOR.branch(self.condition, indent)

        condition_value = self.condition.eval(env, indent+1)
        if condition_value:
            self.true_stmt.eval(env, indent+1)
        else:
            if self.false_stmt:
                self.false_stmt.eval(env, indent+1)

        if MONITOR: MONITOR.end(indent)

        print(toprint + str(env))

    def classify(self, labenv, policy, indent=0):
        lab_cond = self.condition.classify(labenv, policy, indent+1) # unused for now, useful to check policies
        lab1 = self.true_stmt.classify(labenv, policy, indent+1)
        if self.false_stmt:
            lab2 = self.false_stmt.classify(labenv, policy, indent+1)
        else:
            lab2 = policy.top() # top doesn't change glb
        lab = policy.glb(lab1, lab2)
        print(lab_pln(self, lab, indent))
        return lab

class WhileStatement(Statement):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

    def __repr__(self):
        return 'WhileStatement(%s, %s)' % (self.condition, self.body)

    def eval(self, env, indent=0):
        toprint = stmt_pln(self, env, indent)
        unfoldings = []
        level = indent + 1
        condition_value = self.condition.eval(env, level)
        while condition_value:

            if MONITOR: MONITOR.branch(self.condition, level)

            self.body.eval(env, level)

            if MONITOR: MONITOR.end(level)

            unfoldings.append(stmt_pln(self, env, level))
            level += 1
            condition_value = self.condition.eval(env, level)

        for line in reversed(unfoldings):
            print(line + str(env))
        print(toprint + str(env))

    def classify(self, labenv, policy, indent=0):
        lab_cond = self.condition.classify(labenv, policy, indent+1) # unused for now, useful to check policies
        lab = self.body.classify(labenv, policy, indent+1)
        print(lab_pln(self, lab, indent))
        return lab

class IntAexp(Aexp):
    def __init__(self, i):
        self.i = i

    def __repr__(self):
        return 'IntAexp(%d)' % self.i

    def eval(self, env, indent=0):
        print_expr(expr_pln(self, env, indent) + str(self.i))
        return self.i

    def classify(self, labenv, policy, indent=0):
        lab = policy.bottom() # no variables
        print(lab_pln(self, lab, indent))
        return lab

class VarAexp(Aexp):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return 'VarAexp(%s)' % self.name

    def eval(self, env, indent=0):
        toprint = expr_pln(self, env, indent)
        if self.name in env:
            print_expr(toprint + str(env[self.name]))
            return env[self.name]
        else:
            print_expr(toprint + "0")
            return 0

    def classify(self, labenv, policy, indent=0):
        lab = labenv[self.name]
        print(lab_pln(self, lab, indent))
        return lab

class BinopAexp(Aexp):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self):
        return 'BinopAexp(%s, %s, %s)' % (self.op, self.left, self.right)

    def eval(self, env, indent=0):
        toprint = expr_pln(self, env, indent)
        left_value = self.left.eval(env, indent+1)
        right_value = self.right.eval(env, indent+1)
        if self.op == '+':
            value = left_value + right_value
        elif self.op == '-':
            value = left_value - right_value
        elif self.op == '*':
            value = left_value * right_value
        elif self.op == '/':
            value = left_value / right_value
        else:
            raise RuntimeError('unknown operator: ' + self.op)

        print_expr(toprint + str(value))
        return value

    def classify(self, labenv, policy, indent=0):
        lab1 = self.left.classify(labenv, policy, indent+1)
        lab2 = self.right.classify(labenv, policy, indent+1)
        lab = policy.lub(lab1, lab2)
        print(lab_pln(self, lab, indent))
        return lab

class RelopBexp(Bexp):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self):
        return 'RelopBexp(%s, %s, %s)' % (self.op, self.left, self.right)

    def eval(self, env, indent=0):
        toprint = expr_pln(self, env, indent)
        left_value = self.left.eval(env, indent+1)
        right_value = self.right.eval(env, indent+1)
        if self.op == '<':
            value = left_value < right_value
        elif self.op == '<=':
            value = left_value <= right_value
        elif self.op == '>':
            value = left_value > right_value
        elif self.op == '>=':
            value = left_value >= right_value
        elif self.op == '=':
            value = left_value == right_value
        elif self.op == '!=':
            value = left_value != right_value
        else:
            raise RuntimeError('unknown operator: ' + self.op)

        print_expr(toprint + str(value))
        return value

    def classify(self, labenv, policy, indent=0):
        lab1 = self.left.classify(labenv, policy, indent+1)
        lab2 = self.right.classify(labenv, policy, indent+1)
        lab = policy.lub(lab1, lab2)
        print(lab_pln(self, lab, indent))
        return lab

class AndBexp(Bexp):
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def __repr__(self):
        return 'AndBexp(%s, %s)' % (self.left, self.right)

    def eval(self, env, indent=0):
        toprint = expr_pln(self, env, indent)
        left_value = self.left.eval(env, indent+1)
        right_value = self.right.eval(env, indent+1)
        value = left_value and right_value
        print_expr(toprint + str(value))
        return value

    def classify(self, labenv, policy, indent=0):
        lab1 = self.left.classify(labenv, policy, indent+1)
        lab2 = self.right.classify(labenv, policy, indent+1)
        lab = policy.lub(lab1, lab2)
        print(lab_pln(self, lab, indent))
        return lab

class OrBexp(Bexp):
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def __repr__(self):
        return 'OrBexp(%s, %s)' % (self.left, self.right)

    def eval(self, env, indent=0):
        toprint = expr_pln(self, env, indent)
        left_value = self.left.eval(env, indent+1)
        right_value = self.right.eval(env, indent+1)
        value = left_value or right_value
        print_expr(toprint + str(value))
        return value

    def classify(self, labenv, policy, indent=0):
        lab1 = self.left.classify(labenv, policy, indent+1)
        lab2 = self.right.classify(labenv, policy, indent+1)
        lab = policy.lub(lab1, lab2)
        print(lab_pln(self, lab, indent))
        return lab

class NotBexp(Bexp):
    def __init__(self, exp):
        self.exp = exp

    def __repr__(self):
        return 'NotBexp(%s)' % self.exp

    def eval(self, env, indent=0):
        toprint = expr_pln(self, env, indent)
        value = not self.exp.eval(env, indent+1)
        print_expr(toprint + str(value))
        return value

    def classify(self, labenv, policy, indent=0):
        lab = self.exp.classify(labenv, policy, indent+1)
        print(lab_pln(self, lab, indent))
        return lab
