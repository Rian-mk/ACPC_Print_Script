# acpclogin

the only security here is security through obscurity(which is not good). this executable just hides the sftp credentials(very weak) and ip from the end user. what you want is one sftp user per team.
also, the program creates .credentials even if the credentials are wrong(it doesn't check). make sure to alter it before publishing.
