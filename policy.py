class HLCPolicy():
    """High (H) - Low (L) policy for confidentiality: L may flow to H, never H to L.

        H
        |
        L
    """

    def get_sec_classes(self):
        return {"L", "H"}

    def can_flow(self, lab1, lab2):
        return lab1 == "L" or lab2 == "H"

    def lub(self, lab1, lab2):
        # least upper bound: combining anything with H gives H
        if lab1 == "H" or lab2 == "H":
            return "H"
        return "L"

    def glb(self, lab1, lab2):
        # greatest lower bound: the lower of the two
        if lab1 == "L" or lab2 == "L":
            return "L"
        return "H"

    def bottom(self):
        return "L"

    def top(self):
        return "H"
