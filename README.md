# SONAR Modernization

## Overview

You've inherited a package that classifies and detects underwater objects. How cool!

You are resuming development of this capability to meet the needs of today's submarine captains, so it can once again be used in active duty vessels.
However, the code hasn't been updated in decades and it does not use modern software engineering best practices.

## Task

Your primary task is to modernize the legacy SONAR package by re-implementing its functionality in the `sonar-modern` directory, adhering to modern software engineering best practices.

We want our submarine captain to feel confident that the code will work reliably and correctly in mission-critical situations.
At the same time, our dev team must be able to efficiently understand, maintain, and extend this package as future mission requirements evolve.
Your submission should reflect what you feel are the best ways to address these priorities.

> [!TIP]
> We're looking for production ready software that incorporates best-practices for maintainability and development. Consider aspects that contribute to a professional, robust, and easily deployable software package. Don't worry that you're over-engineering it. If you'd want it as part of production code you maintain, then add it!

## Project Structure

We've structured the codebase as a monorepo with legacy code and modernized code side-by-side:

```shell
.
└── packages/
    ├── sonar-legacy/
    │   └── …
    └── sonar-modern/
        └── …
```

You may add and edit files anywhere in the project directory structure as necessary for any tooling you choose to use, but place your modernized implementation of the SONAR application in the `packages/sonar-modern` package directory.

## Language Requirements

The legacy package is written in C.
Write your modern package in either Python or Rust.

## Development Process

You are free to leverage AI tools (eg., Cursor, Copilot, Chat GPT) to assist in your development process. However, the final submission should demonstrate your personal quality standards and engineering decisions. We are interested in your approach to building robust software, not just the output of an AI.

Treat this as though it were an open-source package being built by you in public.

Godspeed.


## Development Journey & Philosophy By David Morris

### Overall Process

1. **Make it work.**  
   Just convert from one language to another. Even if it’s a bit janky, is it shippable now?

2. **Make it “right” (and secure).**  
   At this point, we start implementing testing to secure our functionality. We think of edge cases, runtime errors, etc.

3. **Make it “fast” (and secure).**  
   See if we can go beyond basic data types to specialized modules. Review for validation errors, secrets left behind, etc.

---

### Project Journey

1. **Initial Conversion:**  
   The first task was to convert the code to a Python equivalent and ensure that it runs.

2. **Testing Suite:**  
   Next, I implemented a testing suite to ensure that we are not breaking things as we implement new changes.

3. **Logging:**  
   I replaced print statements with proper logging. These logs also keep timestamps for the system, which is a feature I’d like in a submarine’s black box.

4. **Configuration & Enumerables:**  
   I decoupled configuration from the source code. While at it, I moved contact types to an ENUM in its own file, making it easy to extend beyond the initial four types. Configuration is all that is printed when initiailized. See the /logs/sonar.log file upon every run to see it at work. 

5. **Confidence Calculation Fix:**  
   I noticed a runtime error with Highest Confidence detection, and resolved it by making `main.py` no longer rely on the global variable `g_last_max_confidence`.

6. **Readability Considerations:**  
   I considered enhancing readability by replacing formulas with lambda functions where applicable but ultimately decided against it, as it would not impact performance and could hinder debugging.

7. **Dependency Management:**  
   I scanned for requirements I may have added using `pipreq`.

8. **Performance Improvements:**  
   I researched and adopted NumPy for array operations, as it is both faster than lists and a staple for advanced data science and analysis ([see this article](https://www.geeksforgeeks.org/python-lists-vs-numpy-arrays/)).

9. **Data Validation:**  
   I added tests for common data issues such as non-numeric data, invalid bearing angles, and non-numeric types. Even if data validation is handled elsewhere, it’s important for `analyze()` to check as well—especially when dealing with legacy code.

---

With these enhancements completed, I felt that the codebase was in a more robust, exstenible, and maintainable state; ready for additional modernization and enhancement. At this point, questions of how real SONAR information is to be acquired would be the next step before I'd continue. 

I would also ask to consider how we wish to implement a user interface for visualization, how we intend to maintain a more persistent form of log storage (and what other systems would take interest in those logs), and other design considerations given that SONAR would call for continous data streaming, but I imagine this would take place in another service layer to be discussed with the team and product owners. 

I close this for now for your consideration for my employment.

-David Morris
