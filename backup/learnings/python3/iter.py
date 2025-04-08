list=[1,2,3,4]

it = iter(list)    # 创建迭代器对象
#print (next(it))   # 输出迭代器的下一个元素
#print (next(it))

for x in it:
    print (x, end=", ")
print(" ")


# 可写函数说明
def changeme( mylist ):
   "修改传入的列表"
   mylist.append([1,2,3,4])
   print ("函数内取值: ", mylist)
   return
 
# 调用changeme函数
mylist = [10,20,30]
changeme( mylist )
print ("函数外取值: ", mylist)