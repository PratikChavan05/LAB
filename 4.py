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
        # replace (P,n)
        for pid, val in APTAB.items():
            line = line.replace(f"(P,{pid})", val)

        parts = line.split(maxsplit=1)
        if len(parts) > 0 and parts[0] in MNT:
            nested_name = parts[0]
            operands = split_commas(parts[1]) if len(parts) > 1 else []
            nested_expanded = expand_macro(nested_name, operands, MNT, MDT, KPDTAB)
            expanded.extend(nested_expanded)
        else:
            expanded.append(line)
        i += 1
    return expanded


def run_pass2():
    print("🔵 Loading tables...")
    MNT = load_MNT()
    KPDTAB = load_KPDTAB()
    MDT = load_MDT()
    print("✅ Loaded MNT, KPDTAB, MDT successfully.\n")

    final_output = []

    print("🔵 Expanding macros (including nested)...\n")

    with open("expanded.txt") as f:
        for line in f:
            line = trim(line)
            if not line:
                continue

            word = line.split()[0]
            operands = split_commas(line[len(word):].strip())

            if word in MNT:
                expanded = expand_macro(word, operands, MNT, MDT, KPDTAB)
                final_output.extend(expanded)
            else:
                final_output.append(line)

    with open("final_output.txt", "w") as f:
        for line in final_output:
            f.write(line + "\n")

    print("✅ PASS 2 complete — final_output.txt created!\n")


if __name__ == "__main__":
    run_pass2()
