# SONAR Modernization

You’ve inherited a package that classifies and detects underwater objects. How cool!
We want to deploy it onboard a submarine.

The only problem is that the package isn’t production-ready 😰.
Your task is to modernize the package into Python or Rust.
We want our submarine captain to feel confident the code works in mission-critical systems.

> [!TIP]
> We’re looking for production ready software that incorporates best-practices for maintainability. Don't worry that you’re over-engineering it. If you'd want it as part of production code you maintain, then add it! e.g. Setup the project to use a linting tool.

To ease the refactor, we’re using [Cursor](https://www.cursor.com) and structuring the codebase as a monorepo with legacy code and modernized code side-by-side:

```shell
.
└── packages/
    ├── sonar-legacy/
    │   └── …
    └── sonar-modern/
        └── …
```

Please update `packages/sonar-modern` package with your modernized solution.
Treat this as though it were an open-source package being built by you in public.

Godspeed.
