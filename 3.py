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
            # --- Macro header line ---
            header = trim(lines[i + 1])
            # print(header)
            i += 2

            # Split header: e.g.  INCR &A,&B=5
            parts = header.split(maxsplit=1)
            name = parts[0]
            params = split_commas(parts[1]) if len(parts) > 1 else []
            # print(params)

            PNTAB = {}
            PNTAB_order = []
            PP = 0
            KP = 0
            kpdtp = kp_index
            kp_entries = []

            # --- Parameter parsing ---
            for p in params:
                if '=' in p:  # keyword param
                    pname, defval = [trim(x) for x in p.split('=', 1)]

                    KP += 1
                    KPDTAB.append(KPDTABEntry(pname, defval))
                    kp_entries.append((pname, defval))
                    # print(kp_entries)
                else:
                    pname = trim(p)
                    PP += 1
                PNTAB_order.append(pname)
                PNTAB[pname] = len(PNTAB_order)

            # --- Add entry to MNT ---
            MNT.append(MNTEntry(
                name=name,
                pp=PP,
                kp=KP,
                mdtp=mdt_index,
                kpdtp=(kpdtp if KP > 0 else 0)
            ))
            PNTAB_list_all.append(PNTAB_order)
            kp_index += KP

            # --- Macro body until MEND ---
            while i < len(lines):
                body_line = trim(lines[i])
                i += 1
                if body_line.upper() == "MEND":
                    MDT.append("MEND")
                    mdt_index += 1
                    break

                # Replace parameters by (P, index)
                op_parts = body_line.split(maxsplit=1)
                print(op_parts)
                op = op_parts[0]
                operands = split_commas(op_parts[1]) if len(op_parts) > 1 else []
                replaced = []
                for t in operands:
                    if t.startswith("&") and t in PNTAB:
                        replaced.append(f"(P,{PNTAB[t]})")
                    else:
                        replaced.append(t)
                MDT.append(f"{op} {', '.join(replaced)}")
                mdt_index += 1
        else:
            expanded.append(line)
            i += 1

    return MNT, KPDTAB, MDT, PNTAB_list_all, expanded

# ---------------- File Writers ----------------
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
        for i, m in enumerate(MDT, start=1):
            f.write(f"{i}\t{m}\n")

    with open("PNTAB.txt", "w") as f:
        for idx, ptab in enumerate(PNTABs):
            f.write(f"PNTAB\n")
            for j, pname in enumerate(ptab, start=1):
                f.write(f"{j}\t{pname}\n")
            f.write("\n")

    with open("expanded.txt", "w") as f:
        for line in EXPANDED:
            f.write(line + "\n")

    print("✅ Pass 1 Completed Successfully.")
    print("📂 Files created: MNT.txt, KPDTAB.txt, MDT.txt, PNTAB.txt, expanded.txt")

# ---------------- Runner ----------------
if __name__ == "__main__":
    lines = read_input_file("macro_input.txt")
    if not lines:
        print("⚠️ No input lines found.")
    else:
        MNT, KPDTAB, MDT, PNTABs, EXPANDED = process_macros(lines)
        write_outputs(MNT, KPDTAB, MDT, PNTABs, EXPANDED)
