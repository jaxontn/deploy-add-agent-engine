def shorten_message(message: str) -> str:
    """
    Shorten a message while maintaining its core meaning and important details.

    Args:
        message (str): The message to shorten

    Returns:
        str: A shortened version of the message
    """
    # Remove extra whitespace
    words = message.split()

    # Common filler words to remove
    filler_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
        'before', 'after', 'above', 'below', 'between', 'among', 'is', 'am',
        'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
        'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may',
        'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you',
        'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'
    }

    # Filter out filler words but keep essential ones
    filtered_words = []
    for i, word in enumerate(words):
        # Keep word if it's not a filler word or if it's important for context
        if (word.lower() not in filler_words or
            i == 0 or  # Keep first word
            i == len(words) - 1 or  # Keep last word
            word.istitle() or  # Keep capitalized words (proper nouns)
            word.endswith(('.', '!', '?'))):  # Keep sentence endings
            filtered_words.append(word)

    # If too much was removed, use a simpler approach
    if len(filtered_words) < len(words) * 0.3:
        filtered_words = words

    shortened = ' '.join(filtered_words)

    # Ensure the result is different but meaningful
    if len(shortened) >= len(message) * 0.9:
        # Try more aggressive shortening
        core_words = [w for w in words if w.lower() not in filler_words][:len(words)//2]
        if core_words:
            shortened = ' '.join(core_words)

    return shortened.strip() if shortened.strip() else message