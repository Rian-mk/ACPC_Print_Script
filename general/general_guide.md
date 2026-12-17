# General Guide

## Connecting servers to internet
The judge servers which are (currently) placed in the CE faculty are not connected to the internet 🙂 so you have to use **courses** username and passwords to connect to the internet. Our ancestors have created a [simple script](general/scripts/internet.sh).

### Usage Guide for Login Script

This script is used to automate the login process to the **AUT** (Amirkabir University of Technology) network.

#### **Steps to Use:**

1. **Run the Script:**
   Execute the script in your terminal:
   ```bash
   ./login_script.sh
   ```

2. **Enter Username:**
   - You will be prompted to enter your **Username**. Type it in and press `Enter`.

3. **Enter Password:**
   - You will be prompted to enter your **Password**. Type it in and press `Enter`. (The password will be hidden for security.)

4. **Login:**
   - The script will send your credentials to the AUT login page and log you in.

#### **Prerequisites:**
- Ensure you have `curl` installed on your system.
- Make sure the script is executable:
  ```bash
  chmod +x login_script.sh
  ```

That's it! You are now logged into the AUT network.