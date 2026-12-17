#!/bin/bash

# Define expected versions as variables
GCC_VERSION="11.3.0"
GPP_VERSION="11.3.0"
JAVA_VERSION="17.0.5"
PYPY_VERSION="7.3.10"
KOTLIN_VERSION="1.7.21"


REPORT="icpc_requirements_report.txt"

# Check for the mode argument
if [[ "$1" == "--print" ]]; then
    OUTPUT_TO_TERMINAL=true
else
    OUTPUT_TO_TERMINAL=false
    > $REPORT
fi

# Function to print or write to report
log_output() {
    local message="$1"
    if [[ "$OUTPUT_TO_TERMINAL" == true ]]; then
        echo "$message"
    else
        echo "$message" >> $REPORT
    fi
}

# Function to check version
check_version() {
    local version_check="$1"
    local expected_version="$2"
    local name="$3"
    if [[ "$version_check" == *"$expected_version"* ]]; then
        log_output "$name: Version $expected_version - OK"
    else
        log_output "$name: Version $expected_version - FAIL (Found: $version_check)"
    fi
}

# Check OS
log_output "Checking OS..."
if [[ $(lsb_release -d) == *"Ubuntu"* ]]; then
    log_output "OS: Ubuntu - OK"
else
    log_output "OS: Not Ubuntu - FAIL"
fi

# Check Desktop
log_output "Checking Desktop Environment..."
if [[ "$XDG_CURRENT_DESKTOP" == "GNOME" ]]; then
    log_output "Desktop: GNOME - OK"
else
    log_output "Desktop: Not GNOME - FAIL"
fi

# Check Editors
log_output "Checking Editors..."
EDITORS=("vim" "gvim" "emacs" "gedit" "geany" "kate")
for editor in "${EDITORS[@]}"; do
    if command -v $editor &> /dev/null; then
        log_output "Editor $editor: OK"
    else
        log_output "Editor $editor: FAIL"
    fi
done

# Function to compile test files
compile_test() {
    local compiler="$1"
    local source_file="$2"
    local output_file="$3"
    local source_code="$4"
    local version_command="$5"
    local expected_version="$6"
    
    log_output "Checking $compiler version..."
    local version_output=$($version_command)
    check_version "$version_output" "$expected_version" "$compiler"

    echo -e "$source_code" > $source_file
    $compiler $source_file -o $output_file 2>/dev/null

    if [[ -f $output_file ]]; then
        log_output "$compiler: Compilation Successful - OK"
        rm -f $output_file
    else
        log_output "$compiler: Compilation Failed - FAIL"
    fi

    log_output "*******************************************"
    
    rm -f $source_file
}

# Check Compilers
log_output "Checking Compilers..."

# C Compiler Test
C_TEST='#include <stdio.h>\nint main() { printf("Hello, World!\\n"); return 0; }'
compile_test "gcc" "test.c" "test_c" "$C_TEST" "gcc --version" "$GCC_VERSION"

# C++ Compiler Test
CPP_TEST='#include <iostream>\nint main() { std::cout << "Hello, World!\\n"; return 0; }'
compile_test "g++" "test.cpp" "test_cpp" "$CPP_TEST" "g++ --version" "$GPP_VERSION"

# Java Compiler Test
JAVA_TEST='public class Test { public static void main(String[] args) { System.out.println("Hello, World!"); } }'
compile_test "javac" "Test.java" "Test.class" "$JAVA_TEST" "javac -version" "$JAVA_VERSION"

# PyPy3 Test
PYTHON_TEST='print("Hello, World!")'
compile_test "pypy3" "test.py" "test.pyc" "$PYTHON_TEST" "pypy3 --version" "$PYPY_VERSION"

# Kotlin Compiler Test
KOTLIN_TEST='fun main() { println("Hello, World!") }'
compile_test "kotlinc" "test.kt" "test.jar" "$KOTLIN_TEST" "kotlinc -version" "$KOTLIN_VERSION"

# Check IDEs
log_output "Checking IDEs..."
IDEs=("eclipse" "intellij" "clion" "pycharm" "codeblocks" "code")
for ide in "${IDEs[@]}"; do
    if command -v $ide &> /dev/null; then
        log_output "IDE $ide: OK"
    else
        log_output "IDE $ide: FAIL"
    fi
done



# Variables
STRESS_TEST_TIME=10s
CPU_STRESS_TIME=$STRESS_TEST_TIME  # 5 minutes
MEMORY_STRESS_TIME=$STRESS_TEST_TIME
DISK_STRESS_TIME=$STRESS_TEST_TIME

NUM_CONCURRENT_COMPILE=5  # Number of concurrent compilations
REPORT="system_stability_report.txt"
> $REPORT

# CPU Stress Test
log_output "Starting CPU stress test..."
stress --cpu $(nproc) --timeout $CPU_STRESS_TIME &

# Memory Stress Test
log_output "Starting memory stress test..."
stress --vm 2 --vm-bytes 4G --timeout $MEMORY_STRESS_TIME &

# Disk I/O Stress Test
log_output "Starting disk I/O stress test..."
dd if=/dev/zero of=tempfile bs=1M count=1024 conv=fdatasync,notrunc oflag=direct &
sleep $DISK_STRESS_TIME
rm tempfile

# Concurrent Compilations
log_output "Starting $NUM_CONCURRENT_COMPILE concurrent compilations..."
for i in $(seq 1 $NUM_CONCURRENT_COMPILE); do
    gcc -O2 -o /dev/null large_source_code$i.c &
done


# Monitoring System Resources
log_output "Monitoring system resources..."
while : ; do
    echo -e "\n--- System Stats ---" | tee -a $REPORT
    top -bn1 | grep "Cpu(s)" | tee -a $REPORT
    free -m | tee -a $REPORT
    df -h | tee -a $REPORT
    sleep 5
done


log_output "Check complete. See $REPORT for details."
