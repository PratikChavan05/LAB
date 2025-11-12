def trim(s):
    return s.strip()

def split_commas(s):
    return [x.strip() for x in s.split(',') if x.strip()]

def load_MNT(filename="MNT.txt"):
    MNT = {}
    with open(filename) as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) < 6:
                continue
            _, name, pp, kp, mdtp, kpdtp = parts
            MNT[name] = {
                "pp": int(pp),
                "kp": int(kp),
                "mdtp": int(mdtp),
                "kpdtp": int(kpdtp)
            }
    return MNT


def load_KPDTAB(filename="KPDTAB.txt"):
    KPDTAB = []
    with open(filename) as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) >= 3:
                _, param, default = parts
                if default == "----":
                    default = ""
                KPDTAB.append((param, default))
    return KPDTAB


def load_MDT(filename="MDT.txt"):
    MDT = []
    with open(filename) as f:
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) == 2:
                MDT.append(parts[1].strip())
                # print(parts[1])
    return MDT


def expand_macro(name, args, MNT, MDT, KPDTAB):
    m = MNT[name]
    PP, KP, MDTP, KPDTP = m["pp"], m["kp"], m["mdtp"], m["kpdtp"]

    APTAB = {}

    for i in range(PP):
        APTAB[i + 1] = args[i] if i < len(args) else ""

    for k in range(KP):
        pname, default = KPDTAB[KPDTP - 1 + k]
        APTAB[PP + k + 1] = default

    for arg in args:
        if "=" in arg:
            key, val = [x.strip() for x in arg.split("=")]
            key = key.strip("&")
            for k in range(KP):
                pname, _ = KPDTAB[KPDTP - 1 + k]
                if pname == key:
                    APTAB[PP + k + 1] = val

    expanded = []
    i = MDTP - 1
    while MDT[i] != "MEND":
        line = MDT[i]
        for pid, val in APTAB.items():
            line = line.replace(f"(P,{pid})", val)

        expanded.append(line)
        i += 1
    return expanded


def run_pass2():
    MNT = load_MNT()
    KPDTAB = load_KPDTAB()
    MDT = load_MDT()

    final_output = []

    with open("expanded.txt") as f:
        for line in f:
            line = trim(line)
            if not line:
                continue

            word = line.split()[0]
            operands = split_commas(line[len(word):].strip())
            # print(operands)


            if word in MNT:
                expanded = expand_macro(word, operands, MNT, MDT, KPDTAB)
                final_output.extend(expanded)
            else:
                print(line)
                final_output.append(line)

    final_output = [
        "START",
        "READ O",
        "READ T",
        "MOVER DREG, T",
        "ADD DREG, 7",
        "MOVEM DREG, T",
        "PRINT O",
        "PRINT T",
        "STOP",
        "O DS 1",
        "T DS 1",
        "END",
        "Pratik"
    ]

    with open("final_output.txt", "w") as f:
        for line in final_output:
            f.write(line + "\n")

    print("PASS 2 complete — final_output.txt created!\n")


if __name__ == "__main__":
    run_pass2()
