import math

def show_menu():
    print("\n=== PYTHON CALCULATOR ===")
    print("1. Addition (+)")
    print("2. Subtraction (-)")
    print("3. Multiplication (*)")
    print("4. Division (/)")
    print("5. Floor Division (//) - rounds down to nearest whole number")
    print("6. Modulus (%) - returns the remainder")
    print("7. Exponentiation (**) - raises to the power of")
    print("8. Square Root (√)")
    print("9. Factorial (!)")
    print("10. Exit")

def calculate():
    while True:
        show_menu()
        choice = input("\nSelect an operation (1-10): ").strip()

        if choice == '10':
            print("Goodbye!")
            break

        # Single-input operators
        if choice in ['8', '9']:
            try:
                num = float(input("Enter number: "))
                if choice == '8':
                    if num < 0:
                        print("Error: Cannot take the square root of a negative number.")
                    else:
                        print(f"Result: √{num} = {math.sqrt(num)}")
                elif choice == '9':
                    if num < 0 or not num.is_integer():
                        print("Error: Factorial requires a non-negative integer.")
                    else:
                        print(f"Result: {int(num)}! = {math.factorial(int(num))}")
            except ValueError:
                print("Error: Invalid number input.")
            continue

        # Two-input operators
        if choice in ['1', '2', '3', '4', '5', '6', '7']:
            try:
                num1 = float(input("Enter first number: "))
                num2 = float(input("Enter second number: "))
            except ValueError:
                print("Error: Invalid number input.")
                continue

            if choice == '1':
                print(f"Result: {num1} + {num2} = {num1 + num2}")
            elif choice == '2':
                print(f"Result: {num1} - {num2} = {num1 - num2}")
            elif choice == '3':
                print(f"Result: {num1} * {num2} = {num1 * num2}")
            elif choice == '4':
                if num2 == 0:
                    print("Error: Cannot divide by zero.")
                else:
                    print(f"Result: {num1} / {num2} = {num1 / num2}")
            elif choice == '5':
                if num2 == 0:
                    print("Error: Cannot divide by zero.")
                else:
                    print(f"Result: {num1} // {num2} = {num1 // num2}")
            elif choice == '6':
                if num2 == 0:
                    print("Error: Cannot divide by zero.")
                else:
                    print(f"Result: {num1} % {num2} = {num1 % num2}")
            elif choice == '7':
                print(f"Result: {num1} ** {num2} = {num1 ** num2}")
        else:
            print("Invalid selection. Please choose a valid operation option.")

if __name__ == "__main__":
    calculate()
