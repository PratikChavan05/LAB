#include <iostream>
#include <fstream>
#include <sstream>
#include <map>
#include <vector>
#include <string>
using namespace std;

// ---------- MOT (Mnemonic Opcode Table) ----------
struct MOTEntry
{
    string type; // IS, AD, DL
    string opcode;
};

map<string, MOTEntry> MOT = {
    {"STOP", {"IS", "00"}}, {"ADD", {"IS", "01"}}, {"SUB", {"IS", "02"}}, {"MULT", {"IS", "03"}}, {"MOVER", {"IS", "04"}}, {"MOVEM", {"IS", "05"}}, {"BC", {"IS", "07"}}, {"START", {"AD", "01"}}, {"END", {"AD", "02"}}, {"ORIGIN", {"AD", "03"}}, {"EQU", {"AD", "04"}}, {"LTORG", {"AD", "05"}}, {"DS", {"DL", "02"}}, {"DC", {"DL", "01"}}};

map<string, int> REG = {{"AREG", 1}, {"BREG", 2}, {"CREG", 3}};
map<string, int> CC = {{"LT", 1}, {"LE", 2}, {"EQ", 3}, {"GT", 4}, {"ANY", 5}};

// ---------- Helpers ----------
vector<string> split(string line)
{
    vector<string> parts;
    string temp;
    stringstream ss(line);
    while (ss >> temp)
    {
        if (temp.back() == ',')
            temp.pop_back();
        parts.push_back(temp);
    }
    return parts;
}

// ---------- Main Pass 1 ----------
int main()
{
    ifstream fin("input.txt");
    ofstream symout("SYMTAB.txt");
    ofstream litout("LITTAB.txt");
    ofstream poolout("POOLTAB.txt");
    ofstream icout("IC.txt");

    if (!fin)
    {
        cout << "❌ Error: input.txt not found!\n";
        return 0;
    }

    map<string, int> SYMTAB;
    struct Literal
    {
        string lit;
        int addr;
    };
    vector<Literal> LITTAB;
    vector<int> POOLTAB = {1}; // pool index start from 1
    vector<string> IC;

    string line;
    int LC = 0;

    while (getline(fin, line))
    {
        if (line.empty())
            continue;

        vector<string> parts = split(line);
        if (parts.empty())
            continue;

        string label = "", opcode = "", op1 = "", op2 = "";
        if (MOT.find(parts[0]) == MOT.end())
        {
            label = parts[0];
            opcode = parts[1];
            if (parts.size() > 2)
                op1 = parts[2];
            if (parts.size() > 3)
                op2 = parts[3];
            SYMTAB[label] = LC;
        }
        else
        {
            opcode = parts[0];
            if (parts.size() > 1)
                op1 = parts[1];
            if (parts.size() > 2)
                op2 = parts[2];
        }

        // ---------------- PROCESS OPCODES ----------------
        if (opcode == "START")
        {
            LC = stoi(op1);
            IC.push_back("(AD,01) (C," + op1 + ")");
        }

        else if (opcode == "ORIGIN")
        {
            size_t pos;
            if ((pos = op1.find('+')) != string::npos)
            {
                string sym = op1.substr(0, pos);
                int val = stoi(op1.substr(pos + 1));
                LC = SYMTAB[sym] + val;
                IC.push_back("(AD,03) (S," + sym + ") (C," + to_string(val) + ")");
            }
            else if ((pos = op1.find('-')) != string::npos)
            {
                string sym = op1.substr(0, pos);
                int val = stoi(op1.substr(pos + 1));
                LC = SYMTAB[sym] - val;
                IC.push_back("(AD,03) (S," + sym + ") (C,-" + to_string(val) + ")");
            }
            else
            {
                LC = SYMTAB[op1];
                IC.push_back("(AD,03) (S," + op1 + ")");
            }
        }

        else if (opcode == "LTORG" || opcode == "END")
        {
            IC.push_back("(AD," + MOT[opcode].opcode + ")");
            // Assign addresses to all unassigned literals
            for (int i = 0; i < (int)LITTAB.size(); i++)
            {
                if (LITTAB[i].addr == -1)
                {
                    LITTAB[i].addr = LC++;
                }
            }
            if (opcode == "LTORG")
                POOLTAB.push_back(LITTAB.size() + 1);
            if (opcode == "END")
                break;
        }

        else if (opcode == "DS" || opcode == "DC")
        {
            string val = op1;
            if (val.front() == '\'')
                val = val.substr(1, val.size() - 2);
            IC.push_back("(" + MOT[opcode].type + "," + MOT[opcode].opcode + ") (C," + val + ")");
            if (opcode == "DS")
                LC += stoi(val);
            else
                LC++;
            SYMTAB[label] = LC - (opcode == "DS" ? stoi(val) : 1);
        }

        else if (MOT.find(opcode) != MOT.end() && MOT[opcode].type == "IS")
        {
            string reg = "0", operand = "";
            if (!op1.empty() && REG.find(op1) != REG.end())
                reg = to_string(REG[op1]);

            // Operand may be literal or symbol
            if (!op2.empty())
            {
                if (op2[0] == '=' && op2[1] == '\'')
                {
                    // literal found
                    bool exists = false;
                    for (auto &l : LITTAB)
                        if (l.lit == op2)
                        {
                            exists = true;
                            break;
                        }
                    if (!exists)
                        LITTAB.push_back({op2, -1});
                    int index = 1;
                    for (int i = 0; i < (int)LITTAB.size(); i++)
                        if (LITTAB[i].lit == op2)
                            index = i + 1;
                    operand = "(L," + to_string(index) + ")";
                }
                else
                {
                    // symbol
                    if (SYMTAB.find(op2) == SYMTAB.end())
                        SYMTAB[op2] = -1;
                    operand = "(S," + op2 + ")";
                }
            }

            IC.push_back("(IS," + MOT[opcode].opcode + ") (" + reg + ") " + operand);
            LC++;
        }
    }

    // ---------- OUTPUT FILES ----------
    symout << "SYMBOL\tADDRESS\n";
    for (auto &s : SYMTAB)
        symout << s.first << "\t" << s.second << "\n";

    litout << "INDEX\tLITERAL\tADDRESS\n";
    for (int i = 0; i < (int)LITTAB.size(); i++)
        litout << i + 1 << "\t" << LITTAB[i].lit << "\t" << LITTAB[i].addr << "\n";

    poolout << "POOL#\tSTART_LIT_INDEX\n";
    for (int i = 0; i < (int)POOLTAB.size(); i++)
        poolout << i + 1 << "\t" << POOLTAB[i] << "\n";

    for (auto &ic : IC)
        icout << ic << "\n";

    cout << "✅ Pass 1 completed successfully!\n";
    cout << "Generated: SYMTAB.txt, LITTAB.txt, POOLTAB.txt, IC.txt\n";

    return 0;
}
