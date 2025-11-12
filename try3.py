def load_symtab(filename="SYMTAB.txt"):
    symtab = {}
    with open(filename) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            idx = int(parts[0])
            sym = parts[1]
            addr = int(parts[2])
            symtab[idx] = (sym, addr)
    return symtab


def load_littab(filename="LITTAB.txt"):
    littab = {}
    with open(filename) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            idx = int(parts[0])
            lit = parts[1]
            addr = int(parts[2])
            littab[idx] = (lit, addr)
    return littab


def pass2():
    symtab = load_symtab()
    littab = load_littab()

    with open("IC.txt") as ic, open("output.txt", "w") as out:
        out.write("Machine Code Generated:\n")
        out.write("-----------------------------------\n")

        for line in ic:
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            loc = parts[0]
            part1 = parts[1] if len(parts) > 1 else ""
            part2 = parts[2] if len(parts) > 2 else ""
            part3 = parts[3] if len(parts) > 3 else ""

            # Imperative Statement
            if "(IS" in part1:
                opcode = part1[4:6]
                reg = "0"
                addr = "000"

                # Handle register
                if "(RG" in part2:
                    reg = part2[4:5]
                    print(reg)

                # Handle symbol/literal/address
                if "(S," in part3:
                    idx = int(part3[3:-1])
                    
                    if idx in symtab:
                        addr = str(symtab[idx][1])
                elif "(L," in part3:
                    idx = int(part3[3:-1])
                    if idx in littab:
                        addr = str(littab[idx][1])
                elif "NULL" in part3:
                    addr = "000"

                out.write(f"{loc}\t{opcode}\t{reg}\t{addr}\n")

            # Declarative statements (DL)
            elif "(DL," in part1:
                if part1 == "(DL,01)":  # DC
                    value = part2.strip("()C,")
                    print(f"value is : {value}")
                    out.write(f"{loc}\t00\t0\t{value}\n")
                else:  # DS
                    out.write(f"{loc}\t--\t--\t--\n")

            # Assembler Directives (AD)
            elif "(AD," in part1:
                print(parts)
                # START, END, LTORG, etc — no machine code
                continue

    print("✅ Pass 2 complete! Machine code written to 'output.txt'.")


if __name__ == "__main__":
    pass2()
