

def show_output(title: str, content: str, background: str = "#ffffff", text_color: str = "#000000") -> None:
    """
    Display a titled section of text.
    The background/text_color args are accepted for notebook-compatible call
    signatures but have no effect in a plain terminal.
    """
    bar = "=" * 70
    print(f"\n{bar}")
    print(f"  {title}")
    print(bar)
    print(content)
    print(bar)
