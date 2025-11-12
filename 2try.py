def load_sym():
    symtab ={}
    with open("SYMTAB.txt") as f:
        for line in f:
            line = line.strip()
            if not line :
                continue
                
            parts = line.split()
            idx = int(parts[0])
            sym =parts[1]

            add = int(parts[2])

            symtab[idx] = (sym,add)

    return symtab

def load_lit():
    littab ={}
    with open("LITTAB.txt") as f:
        for line in f:
            line = line.strip()
            if not line :
                continue
                
            parts = line.split()
            idx = int(parts[0])
            sym =parts[1]

            add = int(parts[2])

            littab[idx] = (sym,add)

    return littab



def pass2():
    symtab = load_sym()
    littab =load_lit()

    with open("IC.txt") as ic , open("output3.txt","w") as out:
        for line in ic:
            line = line.strip()
            if not line:
                continue

            parts = line.split()

            loc=parts[0]

            part1 = parts[1] if len(parts)>1 else ""
            part2 = parts[2] if len(parts)>2 else ""
            part3 = parts[3] if len(parts)>3 else ""

            if "(IS" in part1:
                opcode = part1[4:6]
                reg="0"
                addr = "000"

                if "(RG" in part2:
                    reg = part2[4:5]

                if "(S," in part3:
                    idx = int(part3[3:-1])
                    if idx in symtab:
                        addr = str(symtab[idx][1])
                elif "(L," in part3:
                    idx = int(part3[3:-1])
                    if idx in littab:
                        addr = str(littab[idx][1])
                elif "NULL" in part3:
                    addr ="000"

                out.write(f"{loc}\t{opcode}\t{reg}\t{addr}\n")

            elif "(DL," in part1 :
                print("In DL")
                if part1=="(DL,01)":
                    value =  part2.strip("()C,")
                    out.write(f"{loc}\t00\t0\t{value}\n")
                else:  # DS
                    out.write(f"{loc}\t--\t--\t--\n")

            elif "(AD," in part1:
                continue

    print("✅ Pass 2 complete! Machine code written to 'output.txt'.")


if __name__ == "__main__":
    pass2()



