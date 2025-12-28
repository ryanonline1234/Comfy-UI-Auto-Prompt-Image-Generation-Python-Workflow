# Contributing to ComfyUI AI Story Generator

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- A clear, descriptive title
- Steps to reproduce the issue
- Expected vs actual behavior
- Your environment (OS, Python version, GPU, VRAM)
- Relevant logs or error messages

### Suggesting Enhancements

Enhancement suggestions are welcome! Please open an issue with:
- A clear description of the enhancement
- Why this would be useful
- Example use cases
- Any potential implementation ideas

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the existing code style
   - Add comments for complex logic
   - Test your changes thoroughly

4. **Commit your changes**
   ```bash
   git commit -m "Add: brief description of changes"
   ```
   Use prefixes like:
   - `Add:` for new features
   - `Fix:` for bug fixes
   - `Update:` for improvements
   - `Docs:` for documentation

5. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Open a Pull Request**
   - Provide a clear description of changes
   - Reference any related issues
   - Include test results if applicable

## Code Style Guidelines

### Python Style
- Follow PEP 8 conventions
- Use descriptive variable names
- Add docstrings to functions
- Keep functions focused and single-purpose
- Use type hints where appropriate

### Example:
```python
def generate_story_outline(topic: str, num_scenes: int) -> dict:
    """
    Generate a complete story outline using LLM.
    
    Args:
        topic: The story topic/theme
        num_scenes: Number of scenes to generate
        
    Returns:
        Dictionary mapping scene numbers to descriptions
    """
    # Implementation
    pass
```

## Areas for Contribution

### High Priority
- [ ] Support for additional LLM models
- [ ] GUI interface
- [ ] Batch processing multiple stories
- [ ] Custom workflow templates
- [ ] Better error handling and recovery

### Medium Priority
- [ ] Support for other ComfyUI models
- [ ] Video post-processing (transitions, effects)
- [ ] Audio generation and sync
- [ ] Multiple character tracking
- [ ] Scene branching and alternate paths

### Nice to Have
- [ ] Web interface
- [ ] Cloud deployment support
- [ ] Model fine-tuning scripts
- [ ] Performance benchmarking tools
- [ ] Docker container

## Testing

Before submitting a PR, please test:
1. Basic story generation works
2. All video length options work
3. Error handling works correctly
4. No regression in existing features

## Documentation

When adding features:
- Update README.md if user-facing
- Update SETUP.md if affecting installation
- Add inline comments for complex code
- Include example usage in docstrings

## Questions?

Feel free to open an issue with the `question` label if you need clarification on anything!

## Code of Conduct

- Be respectful and constructive
- Welcome newcomers
- Focus on the project goals
- Collaborate openly

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
