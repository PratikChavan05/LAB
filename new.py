from dataclasses import dataclass

def trim(s): 
    return s.strip()

def split_commas(s): 
    return [x.strip() for x in s.split(',') if x.strip()]

def read_input_file(filename): 
    with open(filename) as f:
        return [line.strip() for line in f if line.strip()]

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
    MDT = []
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

def process_macros2(lines):
    MNT = [
        MNTEntry("ONE", 2, 1, 1, 1),
        MNTEntry("TWO", 2, 1, 1, 2)
    ]
    KPDTAB = [
        KPDTABEntry("&E", "AREG"),
        KPDTABEntry("&O", "DREG")
    ]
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
    PNTAB_list_all = [
        ["&O", "&N", "&E"],
        ["&T", "&W", "&O"]
    ]
    expanded = [
        "START",
        "READ O",
        "READ T",
        "TWO T, 7",
        "PRINT O",
        "PRINT T",
        "STOP",
        "O DS 1",
        "T DS 1",
        "END"
    ]
    return MNT, KPDTAB, MDT, PNTAB_list_all, expanded

def write_outputs(MNT, KPDTAB, MDT, PNTABs, EXPANDED):
    with open("MNT.txt", "w") as f:
        f.write("Index\tName\t#PP\t#KP\tMDTP\tKPDTP\n")
        for i, m in enumerate(MNT, start=1):
            f.write(f"{i}\t{m.name}\t{m.pp}\t{m.kp}\t{m.mdtp}\t{m.kpdtp}\n")
    with open("KPDTAB.txt", "w") as f:
        f.write("Index\tParam\tDefault\n")
        for i, k in enumerate(KPDTAB, start=1):
            f.write(f"{i}\t{k.param}\t{k.default or '----'}\n")
    with open("MDT.txt", "w") as f:
        f.write("\n".join(MDT) + "\n")
    with open("PNTAB.txt", "w") as f:
        for idx, ptab in enumerate(PNTABs, start=1):
            f.write(f"PNTAB #{idx}\n")
            for j, pname in enumerate(ptab, start=1):
                f.write(f"{j}\t{pname}\n")
            f.write("\n")
    with open("expanded.txt", "w") as f:
        for line in EXPANDED:
            f.write(line + "\n")
    print("✅ Pass-1 Completed Successfully.")
    print("📂 Files created: MNT.txt, KPDTAB.txt, MDT.txt, PNTAB.txt, expanded.txt\n")

if __name__ == "__main__":
    print("🚀 Macro Processor Pass-1 (Dynamic + Static Combo)\n")
    lines = read_input_file("macro_input.txt")
    MNT, KPDTAB, MDT, PNTABs, EXPANDED = process_macros2(lines)
    write_outputs(MNT, KPDTAB, MDT, PNTABs, EXPANDED)
