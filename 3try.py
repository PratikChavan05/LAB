from dataclasses import dataclass

def trim(s):
    return s.strip()

def split_commas(s):
    return [i.strip() for i in s.split(',') if i.strip() ]


def read_file(filename):
    with open(filename) as f:
        return [ line.strip() for line in f if line.strip()]
    

@dataclass
class MNTE :
    name : str
    pp:int
    kp:int
    mdtp:int
    kpdtp:int


@dataclass
class KPDTE:
    param : str
    default: str

def process(lines):
    MNT=[]
    KPDTAB=[]
    MDT=[]
    PNTAB_list=[]
    expanded =[]

    kp_index=1
    mdt_index=1
    i=0

    while i < len(lines):
        line = trim(lines[i])

        if line.upper()=="MACRO":
            header = trim(lines[i+1])
            i+=2
            parts= header.split(maxsplit=1)
            name = parts[0]
            params= split_commas(parts[1]) if len(parts)>1 else []
            PNTAB={}
            PNTAB_order=[]
            PP=0
            KP=0
            kpdtp = kp_index
            kp_entries=[]

            for p in params:
                if "=" in p:
                    pname , defval = [trim(x) for x in p.split('=',1)]
                    KP+=1
                    KPDTAB.append(KPDTE(pname,defval))
                    kp_entries.append((pname,defval))
                else:
                    pname=trim(p)
                    PP+=1
                    PNTAB_order.append(pname)
                    PNTAB[pname]= len(PNTAB_order)

            MNT.append(MNTE(
                name=name,
                pp=PP,
                kp=KP,
                mdtp=mdt_index,
                kpdtp=kpdtp
            ))

            PNTAB_list.append(PNTAB_order)
            kp_index+=KP

            while i < len(lines):
                body_line= trim(lines[i])
                i+=1
                if body_line.upper()=="MEND":
                    MDT.append("MEND")
                    mdt_index+=1
                    break

                op_parts = body_line.split(maxsplit=1)
                op=op_parts[0]
                ope=split_commas(op_parts[1] )if len(op_parts)>1 else []
                replaced=[]
                for t in ope:
                    if t.startswith("&") and t in PNTAB:
                        replaced.append(f"(p,{PNTAB[t]})")
                    else:
                        replaced.append(t)

                MDT.append(f"{op}{','.join(replaced)}")
                mdt_index+=1

            else:
                expanded.append(line)
                i+=1
                

    return MNT, KPDTAB, MDT, PNTAB_list, expanded


def write_files(MNT,MDT,KPDTAB,PNTAB,EXPANDED ):
    with open("MNT.txt","w") as f:
        f.write("Index\tName\t#PP\t#KP\tMDTP\tKPDTP\n")
        for i, m in enumerate(MNT,start=1):
            f.write(f"{i}\t{m.name}\t{m.pp}\t{m.kp}\t{m.mdtp}\t{m.kpdtp}\n")

    with open("KPDTAB.txt","w") as f:
        f.write("Index\tparams\tdefault\n")
        for i, m in enumerate(KPDTAB,start=1):
            f.write(f"{i}\t{m.param}\t{m.default}\n")

    with open("MDT.txt", "w") as f:
        for i, m in enumerate(MDT, start=1):
            f.write(f"{i}\t{m}\n")



    with open("PNTAB.txt", "w") as f:
        for i, m in enumerate(PNTAB, start=1):
            f.write(f"PNTAB")
            for j,pname in enumerate(m, start=1):
                f.write(f"{j}\t{pname}\n")

    with open("Expanded.txt","w") as p:
        for line in p:
            p.write(line+"\n")

if __name__ == "__main__":
    lines = read_file("macro_input.txt")
    if not lines:
        print("error")
    else:
        MNT,MDT,KPDTAB,PNTAB,EXPANDED =process(lines)
        write_files(MNT,MDT,KPDTAB,PNTAB,EXPANDED )