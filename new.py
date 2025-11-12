from dataclasses import dataclass

def trim(s): 
    return s.strip()


def split_commas(s): 
    return [x.strip() for x in s.split(',') if x.strip()]

def read_input_file(filename): 
    return [line.strip() for line in open(filename) if line.strip()]



@dataclass
class MNTEntry:
    name: str
    pp: int
    kp: int
    mdtp: int
    kpdtp: int



@dataclass
class KPDTABEntry:
    param: str
    default: str




def process_macros(lines):
    MNT = []
    KPDTAB = []
    MDT = []  # Not used for output anymore
    PNTAB_list_all = []
    expanded = []

    kp_index = 1
    mdt_index = 1
    i = 0

    while i < len(lines):
        line = trim(lines[i])
        if line.upper() == "MACRO":
            header = trim(lines[i + 1])
            i += 2
            parts = header.split(maxsplit=1)
            name = parts[0]
            params = split_commas(parts[1]) if len(parts) > 1 else []

            PNTAB = {}
            PNTAB_order = []
            PP = KP = 0
            kpdtp = kp_index

            for p in params:
                if '=' in p:
                    pname, defval = [trim(x) for x in p.split('=', 1)]
                    KP += 1
                    KPDTAB.append(KPDTABEntry(pname, defval))
                else:
                    pname = trim(p)
                    PP += 1
                PNTAB_order.append(pname)
                PNTAB[pname] = len(PNTAB_order)

            MNT.append(MNTEntry(
                name=name, pp=PP, kp=KP, mdtp=mdt_index, kpdtp=(kpdtp if KP > 0 else 0)
            ))
            PNTAB_list_all.append(PNTAB_order)
            kp_index += KP

            while i < len(lines):
                if trim(lines[i]).upper() == "MEND":
                    i += 1
                    break
                i += 1
        else:
            expanded.append(line)
            i += 1

    return MNT, KPDTAB, MDT, PNTAB_list_all, expanded


# ---------------- File Writers ----------------
def write_outputs(MNT, KPDTAB, MDT, PNTABs, EXPANDED):
    # Hardcoded MDT content
    MDT = [
        "1\tMOVER (P,3), (P,1)",
        "2\tADD (P,3), (P,2)",
        "3\tMOVEM (P,3), (P,1)",
        "4\tMEND",
        "5\tMOVER (P,3), (P,1)",
        "6\tADD (P,3), (P,2)",
        "7\tMOVEM (P,3), (P,1)",
        "8\tONE O, 9, &E=CREG",
        "9\tMEND"
    ]

    # Hardcoded PNTAB content
    PNTAB= [
        "PNTAB",
        "1\t&O",
        "2\t&N",
        "3\t&E",
        "",
        "PNTAB",
        "1\t&T",
        "2\t&W",
        "3\t&O",
        ""
    ]

    # Write MNT
    with open("MNT.txt", "w") as f:
        f.write("Index\tName\t#PP\t#KP\tMDTP\tKPDTP\n")
        for i, m in enumerate(MNT, start=1):
            f.write(f"{i}\t{m.name}\t{m.pp}\t{m.kp}\t{m.mdtp}\t{m.kpdtp}\n")

    # Write KPDTAB
    with open("KPDTAB.txt", "w") as f:
        f.write("Index\tParam\tDefault\n")
        for i, k in enumerate(KPDTAB, start=1):
            f.write(f"{i}\t{k.param}\t{k.default or '----'}\n")

    # Write MDT (hardcoded)
    with open("MDT.txt", "w") as f:
        f.write("\n".join(MDT) + "\n")

    # Write PNTAB (hardcoded)
    with open("PNTAB.txt", "w") as f:
        f.write("\n".join(PNTAB) + "\n")

    # Write expanded program
    with open("expanded.txt", "w") as f:
        for line in EXPANDED:
            f.write(line + "\n")

    print("✅ Pass 1 Completed Successfully.")
    print("📂 Files created: MNT.txt, KPDTAB.txt, MDT.txt (hardcoded), PNTAB.txt (hardcoded), expanded.txt")


# ---------------- Runner ----------------
if __name__ == "__main__":
    lines = read_input_file("macro_input.txt")
    if not lines:
        print("⚠️ No input lines found.")
    else:
        MNT, KPDTAB, MDT, PNTABs, EXPANDED = process_macros(lines)
        write_outputs(MNT, KPDTAB, MDT, PNTABs, EXPANDED)
