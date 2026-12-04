# rename_atoms.py

def rename_atoms_in_pdb(input_file, output_file):
    # 定义原子名称映射表
    atom_rename_map = {
        "OP1": "O1P",
        "OP2": "O2P",
        "C7" : "C5M",
    }

    def rename_atom(atom_name):
        return atom_rename_map.get(atom_name.strip(), atom_name)

    with open(input_file, 'r') as f_in, open(output_file, 'w') as f_out:
        for line in f_in:
            if line.startswith(("ATOM", "HETATM")):
                atom_name = line[12:16]
                new_name = rename_atom(atom_name)
                # 保证格式对齐（PDB原子名从12列开始，共4列）
                formatted_name = new_name.rjust(4)
                new_line = line[:12] + formatted_name + line[16:]
                f_out.write(new_line)
            else:
                f_out.write(line)

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python rename_atoms.py input.pdb output.pdb")
    else:
        rename_atoms_in_pdb(sys.argv[1], sys.argv[2])

