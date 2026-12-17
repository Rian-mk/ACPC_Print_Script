#!/bin/bash
read -p "Username: " username
read -sp "Password: " password
curl --data "username=$username&password=$password" https://login.aut.ac.ir/login
