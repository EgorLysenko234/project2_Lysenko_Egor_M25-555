#!/usr/bin/env python3
from primitive_db.engine import welcome

def main():
    print("DB project is running!")
    
    running = True
    while running:
        running = welcome()

if __name__ == "__main__":
    main()
