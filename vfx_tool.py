import argparse, ffmpeg, os, json

parser = argparse.ArgumentParser()
subparser = parser.add_subparsers(dest="command", required=True)

edit_file_parser = subparser.add_parser("edit", help="Get the file the user want to peform actions on.")

edit_file_parser.add_argument("filepath", help="path of the file", nargs="?")
edit_file_parser.add_argument("firstname", help="first name of the owner", nargs="?")
edit_file_parser.add_argument("lastname", help="last name of the owner", nargs="?")

edit_file_parser.add_argument("-watermark", help="add a watermark to the top right of the file.", action="store_true")
edit_file_parser.add_argument("-gif", help="create a gif from the file provided.", action="store_true")
edit_file_parser.add_argument("-thumbnail", help="create a thumbnail from the file provided", action="store_true")
edit_file_parser.add_argument("-metadata", help="export the metadata to an outside file", action="store_true")
edit_file_parser.add_argument("-confidential", help="overlay a big confidential word over the file.", action="store_true")

args = parser.parse_args()

def Create_Watermark(input_file, output_file, watermark):
    ffmpeg.input(input_file).drawtext(text=watermark, x="w-text_w-20", y=20,fontfile='c:\WINDOWS\Fonts\ALGER.TTF',fontsize=24,
        fontcolor='red').output(output_file).run()
    return output_file

def Create_Gif(input_file, output_file):
    ffmpeg.input(input_file, loop=1, framerate=24).output(output_file, t=1).run()
    return output_file

def Create_Thumbnail(input_file, output_file):
    ffmpeg.input(input_file).filter("scale", 200, -1).output(output_file, qscale=2).run()
    return output_file

def Export_Metadata(input_file):
    metadata = ffmpeg.probe(input_file)
    with open("metadata.json", "a") as f:
        json.dump(metadata, f, indent=2)

def Replace_File(src_file, dest_file):
    os.replace(src_file, dest_file)
    os.rename(dest_file, src_file)

def Determine_FileName(input_file, full_name):
    directory_name = os.path.dirname(input_file)
    file_name = os.path.basename(input_file)
    file_name, extension = os.path.splitext(file_name)
    
    if "_VFX_" in file_name:
        current_version = file_name.split("_VFX_")[-1]
        next_version_number = int(current_version.split("version")[-1]) + 1
        next_version = "version" + str(next_version_number)
        new_file_name = os.path.join(directory_name, file_name.split("_VFX_")[0] + f"_VFX_{full_name}_{next_version}" + extension) 
        return new_file_name
    else :
        new_file_name = os.path.join(directory_name, file_name + f"_VFX_{full_name}_version1" + extension)
        return new_file_name 

def Make_Confidential(input_file, output_file):
    file_info = ffmpeg.probe(input_file)
    stream = file_info["streams"][0]
    width = int(stream["width"])
    font_size = max(24, width//8)

    ffmpeg.input(input_file).drawtext(text="CONFIDENTIAL",fontfile=r'C:\WINDOWS\Fonts\arial.ttf',fontsize=font_size, fontcolor="white@0.3", borderw=5, bordercolor="black@0.3", x="(w-text_w)/2", y="(h-text_h)/2").output(output_file, vframes=1).run()
    return output_file

if args.command == "edit":
    full_name = args.firstname + args.lastname
    file_name  = ""
    new_file_name = ""

    if os.path.isfile(args.filepath):
        new_file_name = Determine_FileName(args.filepath, full_name)
    
        if args.watermark and not args.gif and not args.thumbnail and not args.confidential and not args.metadata:
            if "_VFX_" in os.path.basename(new_file_name):
                watermark = os.path.splitext(os.path.basename(new_file_name))[0].split("_VFX_")[0]
            else:
                watermark = os.path.splitext(os.path.basename(new_file_name))[0]

            output_file = Create_Watermark(args.filepath, new_file_name, watermark)
            Replace_File(output_file, args.filepath)
        
        if args.thumbnail and not args.gif and not args.watermark and not args.metadata and not args.confidential:
            Create_Thumbnail(args.filepath, new_file_name)
            Replace_File(output_file, args.filepath)
        
        if args.gif and not args.watermark and not args.thumbnail and not args.metadata and not args.confidential:
            new_file_name = os.path.basename(new_file_name) + ".gif"
            Create_Gif(args.filepath, new_file_name)
        
        if args.watermark and args.thumbnail and not args.gif and not args.metadata and not args.confidential:
            if "_VFX_" in os.path.basename(new_file_name):
                watermark = os.path.splitext(os.path.basename(new_file_name))[0].split("_VFX_")[0]
            else:
                watermark = os.path.splitext(os.path.basename(new_file_name))[0]
            output_file = Create_Watermark(args.filepath, new_file_name, watermark)
            Replace_File(output_file, args.filepath)    
            
            new_file_name = Determine_FileName(output_file, full_name)
            Create_Thumbnail(output_file, new_file_name)
            Replace_File(new_file_name, output_file)
        
        if args.confidential and not args.watermark and not args.thumbnail and not args.gif and not args.metadata:
            if "_VFX_" in os.path.basename(new_file_name):
                watermark = os.path.splitext(os.path.basename(new_file_name))[0].split("_VFX_")[0]
            else:
                watermark = os.path.splitext(os.path.basename(new_file_name))[0]
            output_file = Create_Watermark(args.filepath, new_file_name, watermark)
            Replace_File(output_file, args.filepath)

            new_output_file = Determine_FileName(output_file, full_name)
            Make_Confidential(output_file, new_output_file)
            Replace_File(new_output_file, output_file)

    if os.path.isdir(args.filepath):
        file_dict = {}
        for file_name in os.listdir(args.filepath):
            full_file_name = os.path.join(args.filepath, file_name)
            file_dict[full_file_name] = Determine_FileName(full_file_name, full_name)
        
        if args.watermark and not args.thumbnail and not args.gif and not args.metadata and not args.confidential:
            for input_file, output_file in file_dict.items():
                if "_VFX_" in os.path.basename(input_file):
                    watermark = os.path.splitext(os.path.basename(input_file))[0].split("_VFX_")[0]
                else:
                    watermark = os.path.splitext(os.path.basename(input_file))[0]
                Create_Watermark(input_file, output_file, watermark)
                Replace_File(output_file, input_file)
        
        if args.gif and not args.thumbnail and not args.watermark and not args.metadata and not args.confidential:
            for input_file, output_file in file_dict.items():
                output_file = os.path.splitext(os.path.basename(output_file))[0].split("_VFX_")[0] + f"_VFX_{full_name}_version1.gif"
                Create_Gif(input_file, output_file)
        
        if args.watermark and args.gif and not args.metadata and not args.thumbnail and not args.metadata and not args.confidential:
            new_file_dict = {}
            for input_file, output_file in file_dict.items():
                if "_VFX_" in os.path.basename(input_file):
                    watermark = os.path.splitext(os.path.basename(input_file))[0].split("_VFX_")[0]
                else:
                    watermark = os.path.splitext(os.path.basename(input_file))[0]
                Create_Watermark(input_file, output_file, watermark)
                Replace_File(output_file, input_file)

                new_output_file = Determine_FileName(output_file, full_name)
                new_file_dict[output_file] = new_output_file
            
            for input_file, output_file in new_file_dict.items():
                directory_name = os.path.dirname(output_file)
                base_name = os.path.splitext(os.path.basename(output_file))[0].split(f"_VFX_{full_name}")[0] + f"_VFX_{full_name}_version1.gif"
                output_file = os.path.join(directory_name, base_name)
                Create_Gif(input_file, output_file)
        
        if args.metadata and not args.watermark and not args.thumbnail and not args.confidential and not args.gif:
            for input_file in file_dict:
                Export_Metadata(input_file)
        
        if args.confidential and not args.watermark and not args.thumbnail and not args.gif and not args.metadata:
            new_file_dict = {}
            for input_file, output_file in file_dict.items():
                Make_Confidential(input_file, output_file)
                Replace_File(output_file, input_file)
            
                new_output_file = Determine_FileName(output_file, full_name)
                new_file_dict[output_file] = new_output_file

            for input_file, output_file in new_file_dict.items():
                if "_VFX_" in os.path.basename(input_file):
                    watermark = os.path.splitext(os.path.basename(input_file))[0].split("_VFX_")[0]
                else:
                    watermark = os.path.splitext(os.path.basename(input_file))[0]
                
                Create_Watermark(input_file, output_file, watermark)
                Replace_File(output_file, input_file)

        
