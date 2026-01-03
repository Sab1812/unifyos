class ConditionEvaluator:
    """
    Evaluates approval conditions against runtime context.
    """

    @staticmethod
    def evaluate(condition, context: dict) -> bool:
        left = context.get(condition.condition_key)
        if left is None:
            return False

        # Cast right-hand side
        right = condition.value

        try:
            if isinstance(left, (int, float)):
                right = float(right)
            elif isinstance(left, bool):
                right = right.lower() == "true"
        except Exception:
            return False

        op = condition.operator

        if op == ">":
            return left > right
        if op == ">=":
            return left >= right
        if op == "<":
            return left < right
        if op == "<=":
            return left <= right
        if op == "==":
            return left == right
        if op == "!=":
            return left != right

        return False
