# ICPC World Finals Ubuntu Machine Setup Checklist

## Operating System
- [ ] Ubuntu 22.04.1 LTS (64-bit)

## Desktop Environment
- [ ] GNOME

## Editors
- [ ] vi/vim
- [ ] gvim
- [ ] emacs
- [ ] gedit
- [ ] geany
- [ ] kate

## Programming Languages
- [ ] Java (OpenJDK 17.0.5)
- [ ] C (gcc 11.3.0)
- [ ] C++ (g++ 11.3.0)
- [ ] Python 3 (PyPy 7.3.10 with GCC 11.3.0)
- [ ] Kotlin (Version 1.7.21)

## IDEs
- [ ] Eclipse (4.13)
- [ ] IntelliJ IDEA (2022.3)
- [ ] CLion (2022.3)
- [ ] PyCharm (2022.3)
- [ ] Code::Blocks (20.03-3.1)
- [ ] VS Code (1.74.2)

## Reference Materials
- [ ] C++ STL documentation
- [ ] JDK 17 JavaDocs

## Checking Your Image

To verify that your machine image meets the requirements, you can use the `image_tester.sh` script located in this directory. Follow the instructions below:

1. **Save the Script:**
   Ensure that the `image_tester.sh` script is saved in the same directory where you are running the checks.

2. **Make the Script Executable:**
   Run the following command to make the script executable:
   ```bash
   chmod +x image_tester.sh
   ```

3. **Run the Script:**
   - To generate a report and save it to a file (`icpc_requirements_report.txt`), execute:
     ```bash
     ./image_tester.sh
     ```
   - To print the output directly to the terminal instead of saving it to a file, use:
     ```bash
     ./image_tester.sh --print
     ```

4. **Review the Results:**
   - If running without `--print`, check the generated `icpc_requirements_report.txt` file in the same directory for details on which requirements are met and which are not.
   - If running with `--print`, review the output directly in the terminal.

This script will check for the presence of required software, desktop environment, editors, and IDEs, as well as verify compiler functionality by attempting to compile test files. Ensure all necessary components are installed and correctly configured for a successful setup.
