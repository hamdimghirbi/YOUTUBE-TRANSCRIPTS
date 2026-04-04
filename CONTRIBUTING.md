# Contributing to YouTube Transcript Fetcher

Thank you for considering contributing to this project! 🎉

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Python version and OS
- Relevant logs or error messages

### Suggesting Features

Feature requests are welcome! Please:
- Check existing issues first
- Clearly describe the use case
- Explain how it benefits users
- Provide examples if possible

### Submitting Code

1. **Fork the repository**
   ```bash
   git clone https://github.com/hamdimghirbi/youtube-transcript-fetcher.git
   cd youtube-transcript-fetcher
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Set up development environment**
   ```bash
   # Install uv if not already installed
   pip install uv
   
   # Install dependencies
   uv sync
   
   # Install dev dependencies
   uv sync --group dev
   ```

4. **Make your changes**
   - Write clean, readable code
   - Follow existing code style
   - Add tests for new functionality
   - Update documentation as needed

5. **Run tests**
   ```bash
   pytest tests/ --cov=.
   ```

6. **Lint your code**
   ```bash
   ruff check .
   ruff format .
   ```

7. **Commit with clear messages**
   ```bash
   git commit -m "feat: Add support for X"
   # Use conventional commits: feat:, fix:, docs:, test:, refactor:
   ```

8. **Push and create a Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```

## 📝 Code Style

- Use [Ruff](https://github.com/astral-sh/ruff) for linting and formatting
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Write docstrings for functions and classes
- Keep functions small and focused

## 🧪 Testing

- Write tests for all new features
- Maintain or improve code coverage
- Test edge cases and error conditions
- Use meaningful test names

## 📚 Documentation

- Update README.md for user-facing changes
- Add docstrings to new code
- Update API documentation if endpoints change
- Include examples for new features

## ✅ Pull Request Checklist

Before submitting your PR, ensure:

- [ ] Code follows project style guidelines
- [ ] All tests pass locally
- [ ] New tests added for new functionality
- [ ] Documentation updated
- [ ] Commit messages are clear and descriptive
- [ ] No merge conflicts with main branch

## 🐛 Found a Security Issue?

Please **do not** open a public issue. Instead, email the maintainer directly at [your email or create a security contact].

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙏 Thank You!

Your contributions make this project better for everyone. Every contribution, no matter how small, is valued and appreciated!
