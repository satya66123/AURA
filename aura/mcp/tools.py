def register_default_tools(server):
    @server.register_tool(
        name="add_numbers",
        description="Add two numbers and return their sum.",
    )
    def add_numbers(a: float, b: float) -> float:
        return a + b

    @server.register_tool(
        name="greet_user",
        description="Generate a greeting for a user.",
    )
    def greet_user(name: str) -> str:
        return f"Hello, {name}! Welcome to AURA."

    return {
        "add_numbers": add_numbers,
        "greet_user": greet_user,
    }