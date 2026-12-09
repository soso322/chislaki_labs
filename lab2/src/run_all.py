import exp3
import exp4
import exp5
import exp6
import exp7

if __name__ == "__main__":
    for module in (exp3, exp4, exp5, exp6, exp7):
        print("=====", module.__name__)
        module.main()
