def main():
    # open report csv (output always standardized to csv named report.csv
    
    report_content = open("data/output/report.csv", "r").read()
    print("----- Report Start -----")
    for line in report_content.splitlines():
        for field in line.split(","):
            print(field.strip(), end="\n")
        print()  # Print a newline after each line

    print("----- Report End -----")

if __name__ == "__main__":
    main()