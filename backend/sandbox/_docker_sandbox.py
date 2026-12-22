import docker #this gives me tools for docker container management and killing za container

"""
Concept check: client aur container me kya farak hai? Aur self. kyun lagate hain?
(Hint: client = daemon se connection, container = ek kamra;
self. se har object ka apna container alag rehta hai — 10 parallel agents ke liye zaroori.) 
"""

class DockerSandbox:
    
    def __init__(self):
        self.client = docker.from_env()
        
        self.container = self.client.containers.run ("python:3.12-slim" , "sleep 300" , 
                                                      detach = True , network_mode="none" ,
                                                      mem_limit = "256m" , pids_limit=64 , 
                                                      labels={"harness" : "v1"}) 
        #m matlab yaha  300 seconds hai meow jinda rehega
        
    
    
    def run_container(self , cmd):
        exit_code , out = self.container.exec_run(cmd) ;
        return exit_code , out.decode()
        
        
    def stop(self):
        self.container.remove(force = True)
        
        
        
        
        
        