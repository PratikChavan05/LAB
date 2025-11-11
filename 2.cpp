#include <iostream>
#include <fstream>
#include <sstream>
#include <map>
#include <string>
#include <vector>
using namespace std;

map<int, pair<string, int>> symtab;
map<int, pair<string, int>> littab; 


void loadSymtab()
{
    ifstream fin("SYMTAB.txt");
    string line;
    while (getline(fin, line))
    {
        if (line.empty())
            continue;
        string sym;
        int idx, addr;
        stringstream ss(line);
        ss >> idx >> sym >> addr;
        symtab[idx] = {sym, addr};
    }
    fin.close();
}

void loadLittab()
{
    ifstream fin("LITTAB.txt");
    string line;
    while (getline(fin, line))
    {
        if (line.empty())
            continue;
        string lit;
        int idx, addr;
        stringstream ss(line);
        ss >> idx >> lit >> addr;
        littab[idx] = {lit, addr};
    }
    fin.close();
}

int main()
{
    ifstream ic("IC.txt");      // Intermediate code from Pass 1
    ofstream out("output.txt"); // Final machine code output

    loadSymtab();
    loadLittab();

    string line;
    out << "Machine Code Generated:\n";
    out << "-----------------------------------\n";

    while (getline(ic, line))
    {
        if (line.empty())
            continue;
        stringstream ss(line);
        string loc, part1, part2, part3;
        ss >> loc >> part1 >> part2 >> part3;

        if (part1.find("(IS") != string::npos)
        {
            string opcode = part1.substr(4, 2); // extract opcode
            string reg = "0", addr = "000";

            // Handle register
            if (part2.find("(RG") != string::npos)
                reg = part2.substr(4, 1);

            // Handle address/symbol/literal
            if (part3.find("(S,") != string::npos)
            {
                int idx = stoi(part3.substr(3, part3.size() - 4));
                addr = to_string(symtab[idx].second);
            }
            else if (part3.find("(L,") != string::npos)
            {
                int idx = stoi(part3.substr(3, part3.size() - 4));
                addr = to_string(littab[idx].second);
            }
            else if (part3 == "NULL")
            {
                addr = "000";
            }

            out << loc << "  " << opcode << " " << reg << " " << addr << endl;
        }
        else if (part1.find("(DL,") != string::npos)
        {
            // Declarative statement (like DS/DC)
            if (part1 == "(DL,01)")
            { // DC
                out << loc << "  00  0  " << part2.substr(1, part2.size() - 2) << endl;
            }
            else
            { // DS - no code generated
                out << loc << "  --  --  --" << endl;
            }
        }
        else if (part1.find("(AD,") != string::npos)
        {
            // Assembler directive (START, END, LTORG, etc) – no code
            continue;
        }
    }

    out.close();
    ic.close();

    cout << "✅ Pass 2 complete! Machine code written to 'output.txt'.\n";
    return 0;
}
